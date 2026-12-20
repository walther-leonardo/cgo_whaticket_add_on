import json
import re
import secrets
from datetime import datetime, timedelta
from .db import LIMA, now
from .whaticket_client import UpstreamError

class RuleError(Exception):
    def __init__(self, code, message, status=400):
        self.code, self.message, self.status = code, message, status

def phone(value):
    value = re.sub(r"[ +()\-]", "", value)
    if re.fullmatch(r"9[0-9]{8}", value):
        return "51" + value
    if re.fullmatch(r"519[0-9]{8}", value):
        return value
    raise RuleError("invalid_phone", "Introduce un móvil peruano de 9 dígitos.")

def state(t):
    return {k: t.get(k) for k in ("id", "userId", "queueId", "status", "connectionExternalId", "updatedAt")} | {"phone": phone(t["contact"]["number"])}

def catalog_names(api, path, key):
    try:
        data = api.request('GET', path)
        rows = data[key]
        if not isinstance(rows, list):
            raise UpstreamError('api_invalid_response')
        return {row['id']: row['name'] for row in rows if row.get('name')}
    except UpstreamError as e:
        if e.code in ('api_401', 'api_403', 'api_422'):
            return {}
        raise
    except (KeyError, TypeError, AttributeError):
        raise UpstreamError('api_invalid_response') from None


def search(db, api, device, number):
    number = phone(number)
    matches = []
    for t in api.tickets(number):
        try:
            if phone(t.get("contact", {}).get("number", "")) != number:
                continue
        except RuleError:
            continue
        matches.append(t)
    matches.sort(key=lambda t: t.get("updatedAt", ""), reverse=True)
    matches.sort(key=lambda t: t.get("status") not in ("open", "pending"))
    users = catalog_names(api, '/users', 'users') if matches else {}
    queues = catalog_names(api, '/queues', 'queues') if matches else {}
    connections = catalog_names(api, '/connections', 'connections') if matches else {}
    out = []
    for t in matches[:3]:
        snapshot = secrets.token_urlsafe(32)
        db.execute("INSERT INTO confirmations VALUES (?,?,?,?,?)", (snapshot, device['id'], t['id'], json.dumps(state(t)), (datetime.now(LIMA)+timedelta(minutes=5)).isoformat()))
        transferable = t['status'] in ('open', 'pending', 'closed')
        out.append(dict(ticket_id=t['id'], connection_id=t.get('connectionExternalId'), connection_name=connections.get(t.get('connectionExternalId'), 'Conexión sin nombre disponible'),
          contact_name=t['contact'].get('name', ''), phone=number, status=t['status'],
          owner_id=t.get('userId'), owner_name=users.get(t.get('userId'), 'Responsable sin nombre disponible') if t.get('userId') else 'Sin asignar',
          queue_id=t.get('queueId'), queue_name=queues.get(t.get('queueId'), 'Departamento sin nombre disponible') if t.get('queueId') else 'Sin departamento',
          destination=device['user_id'], destination_queue=device['queue_id'] if device['role']=='operator' else t.get('queueId'),
          destination_name=users.get(device['user_id'], 'Usuario aprobado sin nombre disponible'),
          destination_queue_name=queues.get(device['queue_id'] if device['role']=='operator' else t.get('queueId'), 'Departamento sin nombre disponible') if (device['queue_id'] if device['role']=='operator' else t.get('queueId')) else 'Sin departamento',
          last_activity=t.get('updatedAt'), transferable=transferable, reason='' if transferable else 'Estado de chat no compatible.', snapshot=snapshot))
    db.commit()
    return {'matches': out}

def take(db, api, device, ticket_id, snapshot):
    row = db.execute('SELECT * FROM confirmations WHERE snapshot=? AND device_id=? AND ticket_id=? AND expires>?', (snapshot,device['id'],ticket_id,now())).fetchone()
    if not row:
        raise RuleError('invalid_snapshot','Busca nuevamente el chat.',409)
    before = json.loads(row['data'])
    current = api.ticket(ticket_id)
    if state(current) != before:
        raise RuleError('conflict','El chat cambió. Busca nuevamente.',409)
    queue = device['queue_id'] if device['role']=='operator' else current.get('queueId')
    reference = secrets.token_hex(8)
    result = 'failed'
    mutation_attempted = False
    try:
        if current['status'] not in ('open','pending','closed'):
            result = 'unsupported_resolved'
        elif current.get('userId') == device['user_id'] and current.get('queueId') == queue:
            result = 'already_owned'
        else:
            db.execute('DELETE FROM confirmations WHERE snapshot=?',(snapshot,))
            db.commit()
            mutation_attempted = True
            if current['status']=='pending':
                api.request('POST',f'/tickets/{ticket_id}/assign',json={'userId':device['user_id']})
                interim = api.ticket(ticket_id)
                if interim.get('userId') != device['user_id'] or interim.get('status') != 'open':
                    raise UpstreamError('partial_or_unverified')
                if interim.get('queueId') != queue:
                    try:
                        api.request('POST',f'/tickets/{ticket_id}/transfer',json={'userId':device['user_id'],'queueId':queue})
                    except UpstreamError:
                        raise UpstreamError('partial_or_unverified') from None
            else:
                api.request('POST',f'/tickets/{ticket_id}/transfer',json={'userId':device['user_id'],'queueId':queue})
            final = api.ticket(ticket_id)
            expected_status = 'open' if current['status']=='pending' else current['status']
            if final.get('userId') != device['user_id'] or final.get('queueId') != queue or final.get('status') != expected_status:
                raise UpstreamError('partial_or_unverified')
            result='success'
    except UpstreamError as e:
        result=('partial_or_unverified' if mutation_attempted else e.code)
    finally:
        db.execute('INSERT INTO transfer_audit VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',(reference,now(),device['id'],device['user_id'],before['phone'],ticket_id,before['connectionExternalId'],before['userId'],before['queueId'],device['user_id'],queue,result))
        db.commit()
    messages={'success':'Chat asignado y verificado.','already_owned':'Este chat ya está asignado a ti','unsupported_resolved':'No disponible para chats resueltos.'}
    return {'result':result,'reference':reference,'message':messages.get(result,'No se pudo verificar la transferencia. Puede haber cambios parciales; solicita revisión y no reintentes. Referencia: '+reference)}
