import copy
import json
import secrets
import pytest
from fastapi.testclient import TestClient
from server import app as module, db, service
from server.whaticket_client import Whaticket, UpstreamError

NUMBER='51900000000'
class Fake:
    def __init__(self):
        self.rows=[{'id':'ticket-1','status':'open','userId':'old','queueId':'other','connectionExternalId':'connection-1','updatedAt':'2026-12-19T10:00:00Z','contact':{'number':NUMBER,'name':'Prueba sintética'}}]
        self.calls=[]; self.fail=None; self.ambiguous=False
    def tickets(self,p): return copy.deepcopy(self.rows)
    def ticket(self,i): return copy.deepcopy(next(t for t in self.rows if t['id']==i))
    def request(self,method,path,**kwargs):
        if method == 'GET':
            catalogs = {'/users': {'users': [{'id':'old','name':'Responsable de prueba'}, {'id':'me','name':'Destino de prueba'}]},
                '/queues': {'queues': [{'id':'other','name':'Departamento original'}, {'id':'mine','name':'Departamento destino'}]},
                '/connections': {'connections': [{'id':'connection-1','name':'Conexión de prueba'}]}}
            return copy.deepcopy(catalogs[path])
        self.calls.append((method,path,kwargs))
        if self.fail: raise UpstreamError(self.fail)
        t=self.rows[0]
        if not self.ambiguous:
            t['userId']=kwargs['json']['userId']
            if path.endswith('/assign'): t['status']='open'
            t['queueId']=kwargs['json'].get('queueId',t['queueId'])
        return copy.deepcopy(t)

@pytest.fixture
def env(tmp_path,monkeypatch):
    path=str(tmp_path/'test.sqlite3'); monkeypatch.setenv('DATABASE_PATH',path)
    fake=Fake(); monkeypatch.setattr(module,'api',fake)
    client=TestClient(module.app)
    secret=secrets.token_urlsafe(32)
    result=client.post('/v1/enroll',json={'display_name':'Prueba','device_secret':secret}).json()
    conn=db.connect(); conn.execute("UPDATE devices SET status='approved',user_id='me',role='operator',queue_id='mine'");conn.commit()
    yield client,conn,fake,{'Authorization':'Device '+secret},result['request_id']
    conn.close()

def find(env):
    c,_,_,h,_=env
    return c.post('/v1/chats/search',headers=h,json={'phone':NUMBER}).json()['matches'][0]
def take(env,match):
    return env[0].post('/v1/chats/'+match['ticket_id']+'/take',headers=env[3],json={'snapshot':match['snapshot']})

@pytest.mark.parametrize('value',['900000000','51900000000','+51 900 000 000'])
def test_phone(value): assert service.phone(value)==NUMBER
@pytest.mark.parametrize('value',['800000000','abc','519000000001','','９００００００００'])
def test_invalid(value):
    with pytest.raises(service.RuleError): service.phone(value)

def test_success_audit(env):
    assert take(env,find(env)).json()['result']=='success'
    assert env[1].execute('SELECT count(*) FROM transfer_audit').fetchone()[0]==1
    assert env[2].calls[0][1].endswith('/transfer')

def test_pending_two_operations(env):
    env[2].rows[0]['status']='pending'; env[2].rows[0]['userId']=None
    assert take(env,find(env)).json()['result']=='success'
    assert [x[1].split('/')[-1] for x in env[2].calls]==['assign','transfer']

def test_admin_preserves(env):
    env[1].execute("UPDATE devices SET role='admin',queue_id=NULL");env[1].commit()
    assert take(env,find(env)).json()['result']=='success'
    assert env[2].rows[0]['queueId']=='other'

def test_noop(env):
    env[2].rows[0].update(userId='me',queueId='mine')
    assert take(env,find(env)).json()['result']=='already_owned'; assert not env[2].calls

def test_closed(env):
    env[2].rows[0]['status']='closed'; m=find(env)
    assert m['transferable']; assert take(env,m).json()['result']=='success'
    assert env[2].rows[0]['status']=='closed'
    assert env[2].calls[0][1].endswith('/transfer')

@pytest.mark.parametrize('field,value',[('userId','new'),('queueId','new'),('status','closed')])
def test_conflict(env,field,value):
    m=find(env); env[2].rows[0][field]=value
    assert take(env,m).status_code==409; assert not env[2].calls

@pytest.mark.parametrize('code',['api_401','api_403','api_429','api_500','api_unavailable'])
def test_failure(env,code):
    env[2].fail=code
    assert take(env,find(env)).json()['result']=='partial_or_unverified'

def test_ambiguous(env):
    env[2].ambiguous=True
    assert take(env,find(env)).json()['result']=='partial_or_unverified'

def test_security(env):
    c,conn,f,h,i=env
    assert c.post('/v1/chats/search',json={'phone':NUMBER}).status_code==401
    assert c.post('/v1/chats/search',headers=h,json={'phone':NUMBER,'userId':'attacker'}).status_code==422
    assert c.post('/v1/chats/arbitrary/take',headers=h,json={'snapshot':'bogus'}).status_code==409
    conn.execute("UPDATE devices SET status='pending'");conn.commit()
    assert c.post('/v1/chats/search',headers=h,json={'phone':NUMBER}).status_code==403
    conn.execute("UPDATE devices SET status='revoked'");conn.commit()
    assert c.get('/v1/enroll/'+i,headers=h).status_code==401

def test_exact_priority_limit(env):
    f=env[2]; base=f.rows[0]
    f.rows=[dict(copy.deepcopy(base),id=str(i),status='closed' if i==4 else 'open',updatedAt=str(i)) for i in range(5)]
    bad=copy.deepcopy(base);bad['contact']['number']='51911111111';f.rows.append(bad)
    result=env[0].post('/v1/chats/search',headers=env[3],json={'phone':NUMBER}).json()['matches']
    assert [m['ticket_id'] for m in result]==['3','2','1']

def test_invalid_no_upstream(env):
    assert env[0].post('/v1/chats/search',headers=env[3],json={'phone':'bad'}).status_code==400
    assert not env[2].calls

def test_persistence_hash(env):
    conn=db.connect(); assert conn.execute('SELECT status FROM devices').fetchone()[0]=='approved'
    assert conn.execute('SELECT secret_hash FROM devices').fetchone()[0] not in str(env[3]); conn.close()

def test_pagination():
    api=Whaticket(); calls=[]
    def request(method,path,**kw):
        calls.append(copy.deepcopy(kw))
        return {'tickets':[{'id':'a','updatedAt':'today'}],'hasMore':True} if len(calls)==1 else {'tickets':[],'hasMore':False}
    api.request=request
    assert len(api.tickets(NUMBER))==1
    assert calls[1]['params']['cursorId']=='a'

def test_manifest():
    from pathlib import Path
    manifest=json.loads(Path('extension/manifest.json').read_text())
    assert manifest['permissions']==['storage']
    assert 'content_scripts' not in manifest
    assert 'tabs.' not in Path('extension/popup.js').read_text()

def test_audit_cleanup_and_csv(env,tmp_path,monkeypatch):
    from server.cli import main
    import sys
    conn=env[1]
    for ref,date in [('old','2020-01-01T00:00:00-05:00'),('recent',db.now())]:
        conn.execute('INSERT INTO transfer_audit VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',(ref,date,'synthetic','synthetic',NUMBER,'synthetic',None,None,None,None,None,'test'))
    conn.commit()
    output=tmp_path/'audit.csv'
    monkeypatch.setattr(sys,'argv',['cli','export-audit','--output',str(output)])
    main()
    assert output.read_bytes().startswith(b'\xef\xbb\xbf')
    assert 'recent' in output.read_text(encoding='utf-8-sig') and 'old,' not in output.read_text(encoding='utf-8-sig')

def test_multiple_devices_expiry_wrong_secret(env):
    c,conn,f,h,i=env
    secret=secrets.token_urlsafe(32)
    r=c.post('/v1/enroll',json={'display_name':'Prueba','device_secret':secret}).json()
    assert r['request_id']!=i
    assert c.get('/v1/enroll/'+i,headers={'Authorization':'Device '+secret}).status_code==403
    conn.execute("UPDATE devices SET created='2020-01-01' WHERE id=?",(r['request_id'],));conn.commit()
    assert c.get('/v1/enroll/'+r['request_id'],headers={'Authorization':'Device '+secret}).status_code==403

def test_partial_second_operation(env):
    f=env[2];f.rows[0]['status']='pending';f.rows[0]['userId']=None
    original=f.request
    def request(method,path,**kw):
        if path.endswith('/transfer'): raise UpstreamError('api_403')
        return original(method,path,**kw)
    f.request=request
    assert take(env,find(env)).json()['result']=='partial_or_unverified'
    assert f.rows[0]['userId']=='me' and f.rows[0]['queueId']=='other'

def test_closed_unexpected_reopen_is_not_success(env):
    f=env[2];f.rows[0]['status']='closed'
    original=f.request
    def request(method,path,**kw):
        result=original(method,path,**kw)
        if method == 'POST': f.rows[0]['status']='open'
        return result
    f.request=request
    assert take(env,find(env)).json()['result']=='partial_or_unverified'

def test_token_alias(monkeypatch):
    import httpx
    monkeypatch.delenv('WHATICKET_API_TOKEN',raising=False)
    monkeypatch.setenv('WHATICKET_TOKEN','synthetic-token')
    calls=[]
    class Client:
        def __init__(self,**kw): pass
        def __enter__(self): return self
        def __exit__(self,*a): pass
        def request(self,method,url,**kw):
            calls.append(kw['headers']['Authorization'])
            return httpx.Response(200,json={'ok':True})
    monkeypatch.setattr(httpx,'Client',Client)
    assert Whaticket().request('GET','/me')=={'ok':True}
    assert calls==['Bearer synthetic-token']

def test_names_from_catalogs(env):
    m=find(env)
    assert m['owner_name']=='Responsable de prueba'
    assert m['connection_name']=='Conexión de prueba'
    assert m['queue_name']=='Departamento original'
    assert m['destination_name']=='Destino de prueba'
    assert m['destination_queue_name']=='Departamento destino'
    assert not env[2].calls  # seleccionar/buscar no transfiere

def test_catalog_permission_fallback(env):
    original=env[2].request
    def request(method,path,**kw):
        if path=='/connections': raise UpstreamError('api_401')
        return original(method,path,**kw)
    env[2].request=request
    m=find(env)
    assert m['connection_name']=='Conexión sin nombre disponible'
    assert m['connection_name']!=m['connection_id']
    assert m['owner_name']=='Responsable de prueba'

def test_missing_names_not_invented(env):
    env[2].rows[0].update(userId='unknown',queueId=None,connectionExternalId=None)
    m=find(env)
    assert m['owner_name']=='Responsable sin nombre disponible'
    assert m['queue_name']=='Sin departamento'
    assert m['connection_name']=='Conexión sin nombre disponible'

def test_validation_does_not_echo_secret(env):
    invalid='credential-that-must-not-be-returned'
    r=env[0].post('/v1/enroll',json={'display_name':'Prueba','device_secret':invalid})
    assert r.status_code==422 and invalid not in r.text

def test_snapshot_other_device_and_expired(env):
    c,conn,f,h,i=env;m=find(env)
    secret=secrets.token_urlsafe(32)
    r=c.post('/v1/enroll',json={'display_name':'Segundo','device_secret':secret}).json()
    conn.execute("UPDATE devices SET status='approved',user_id='me',role='admin' WHERE id=?",(r['request_id'],));conn.commit()
    other={'Authorization':'Device '+secret}
    assert c.post('/v1/chats/'+m['ticket_id']+'/take',headers=other,json={'snapshot':m['snapshot']}).status_code==409
    conn.execute("UPDATE confirmations SET expires='2000-01-01'");conn.commit()
    assert take(env,m).status_code==409
    assert not f.calls

def test_wrong_credential_and_queue_spoof(env):
    c,conn,f,h,i=env
    assert c.post('/v1/chats/search',headers={'Authorization':'Device wrong'},json={'phone':NUMBER}).status_code==401
    assert c.post('/v1/chats/search',headers=h,json={'phone':NUMBER,'queueId':'attacker'}).status_code==422

def test_retention_calendar_year_boundary(env,monkeypatch):
    from datetime import datetime
    class Frozen(datetime):
        @classmethod
        def now(cls,tz=None): return cls(2026,12,19,12,0,0,tzinfo=db.LIMA)
    monkeypatch.setattr(db,'datetime',Frozen)
    conn=env[1]
    for ref,date in [('before','2025-12-19T11:59:59-05:00'),('boundary','2025-12-19T12:00:00-05:00'),('after','2025-12-19T12:00:01-05:00')]:
        conn.execute('INSERT INTO transfer_audit VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',(ref,date,'synthetic','synthetic',NUMBER,'synthetic',None,None,None,None,None,'test'))
    conn.commit();db.prune(conn)
    assert {r[0] for r in conn.execute('SELECT reference FROM transfer_audit')}=={'boundary','after'}

def test_csv_formula_and_no_secret(env,tmp_path,monkeypatch):
    import sys
    from server.cli import main
    conn=env[1]
    conn.execute('INSERT INTO transfer_audit VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',('synthetic',db.now(),'synthetic','=FORMULA()',NUMBER,'synthetic',None,None,None,None,None,'test'));conn.commit()
    output=tmp_path/'export.csv'
    monkeypatch.setattr(sys,'argv',['cli','export-audit','--output',str(output)]);main()
    text=output.read_text(encoding='utf-8-sig')
    assert "'=FORMULA()" in text
    assert env[3]['Authorization'][7:] not in text
