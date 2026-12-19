"""Prueba real explícita: solo el chat guardado por probe_api; restaura propietario/departamento."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from server import db, service
from server.whaticket_client import Whaticket, UpstreamError


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--state',required=True,type=Path)
    p.add_argument('--admin-user-id',required=True)
    p.add_argument('--operator-user-id',required=True)
    p.add_argument('--operator-queue-id',required=True)
    args=p.parse_args()
    load_dotenv(Path(__file__).resolve().parents[1]/'.env')
    saved=json.loads(args.state.read_text())
    if len(saved['tickets'])!=1: p.error('Se requiere un único chat autorizado')
    initial=saved['tickets'][0]
    if initial['status']!='open' or not initial['userId']: p.error('Se requiere chat abierto con responsable para restauración')
    os.environ['DATABASE_PATH']=str(args.state.parent/'acceptance.sqlite3')
    from server.app import app
    api=Whaticket(); current=api.ticket(initial['id'])
    if service.state(current)!=service.state(initial): p.error('El estado cambió desde la consulta; no mutar')
    client=TestClient(app)
    def enroll(role,uid,queue=None):
        secret=secrets.token_urlsafe(32)
        r=client.post('/v1/enroll',json={'display_name':'Prueba controlada '+role,'device_secret':secret});r.raise_for_status()
        ident=r.json()['request_id']
        cmd=[sys.executable,'-m','server.cli','approve',ident,'--user-id',uid,'--role',role]
        if queue: cmd+=['--queue-id',queue]
        subprocess.run(cmd,check=True,capture_output=True)
        return {'Authorization':'Device '+secret}
    def take(headers):
        r=client.post('/v1/chats/search',headers=headers,json={'phone':saved['phone']});r.raise_for_status()
        matches=r.json()['matches']
        match=next(m for m in matches if m['ticket_id']==initial['id'])
        r=client.post('/v1/chats/'+initial['id']+'/take',headers=headers,json={'snapshot':match['snapshot']});r.raise_for_status()
        return r.json()['result']
    admin=enroll('admin',args.admin_user_id)
    operator=enroll('operator',args.operator_user_id,args.operator_queue_id)
    safe_to_restore=False
    try:
        safe_to_restore=True
        result=take(operator)
        print('OPERATOR_TRANSFER',result)
        if result not in ('success','already_owned'): raise RuntimeError('Detener: resultado no verificado')
        after=api.ticket(initial['id'])
        if after['userId']!=args.operator_user_id or after['queueId']!=args.operator_queue_id or after['status']!='open': raise RuntimeError('Discrepancia operador')
        result=take(admin); print('ADMIN_TRANSFER',result)
        if result not in ('success','already_owned'): raise RuntimeError('Detener: resultado no verificado')
        after=api.ticket(initial['id'])
        if after['userId']!=args.admin_user_id or after['queueId']!=args.operator_queue_id or after['status']!='open': raise RuntimeError('Discrepancia admin')
        print('ADMIN_PRESERVES_QUEUE_OK')
        print('NOOP',take(admin))
    finally:
        if safe_to_restore:
            current=api.ticket(initial['id'])
            if current['status']!='open' or current.get('queueId') not in (args.operator_queue_id,initial['queueId']) or current.get('userId') not in (args.admin_user_id,args.operator_user_id,initial['userId']):
                raise RuntimeError('Cambio inesperado: restauración automática detenida')
            if current.get('userId')!=initial['userId'] or current.get('queueId')!=initial['queueId']:
                api.request('POST','/tickets/'+initial['id']+'/transfer',json={'userId':initial['userId'],'queueId':initial['queueId']})
            restored=api.ticket(initial['id'])
            if any(restored.get(k)!=initial.get(k) for k in ('status','userId','queueId')): raise RuntimeError('Restauración NO verificada')
            print('RESTORED_OWNER_QUEUE_STATUS_OK; historial de transferencias permanece')
        with closing(db.connect()) as conn:
            conn.execute("UPDATE devices SET status='revoked'");conn.commit()

if __name__=='__main__': main()
