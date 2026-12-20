import os
import re
import secrets
import threading
from contextlib import closing
from datetime import datetime, timedelta
from dotenv import load_dotenv
from fastapi import FastAPI, Header, Depends
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ConfigDict, Field
from . import db, service
from .whaticket_client import Whaticket, UpstreamError

load_dotenv()
app = FastAPI(title='Whaticket add-on', docs_url=None, redoc_url=None)
api = Whaticket()
take_lock = threading.Lock()

class Body(BaseModel):
    model_config = ConfigDict(extra='forbid')
class Enrollment(Body):
    display_name: str = Field(min_length=1,max_length=80)
    device_label: str = Field(default='',max_length=80)
    device_secret: str = Field(pattern=r'^[A-Za-z0-9_-]{43,128}$')
class Search(Body):
    phone: str = Field(max_length=40)
class Take(Body):
    snapshot: str = Field(max_length=100)

def connection():
    with closing(db.connect()) as conn:
        yield conn

def device(authorization: str = Header(default=''), conn=Depends(connection)):
    if not authorization.startswith('Device '):
        raise service.RuleError('unauthorized','Instalación no autorizada.',401)
    row=conn.execute('SELECT * FROM devices WHERE secret_hash=?',(db.digest(authorization[7:]),)).fetchone()
    if not row or row['status'] not in ('pending','approved'):
        raise service.RuleError('unauthorized','Instalación no autorizada.',401)
    return dict(row)

def approved(d=Depends(device)):
    if d['status']!='approved':
        raise service.RuleError('pending','Aprobación pendiente.',403)
    return d

@app.exception_handler(RequestValidationError)
async def validation_handler(request,e):
    return JSONResponse(status_code=422,content={'code':'invalid_input','message':'Revisa los datos ingresados.'})

@app.exception_handler(service.RuleError)
async def rule_handler(request,e):
    return JSONResponse(status_code=e.status,content={'code':e.code,'message':e.message})

@app.exception_handler(UpstreamError)
async def upstream_handler(request,e):
    return JSONResponse(status_code=502,content={'code':e.code,'reference':secrets.token_hex(8),'message':'No se pudo consultar Whaticket. Solicita revisión del servicio.'})

@app.get('/health')
def health():
    return {'status':'ok'}

@app.post('/v1/enroll')
def enroll(b:Enrollment,conn=Depends(connection)):
    existing=conn.execute('SELECT * FROM devices WHERE secret_hash=?',(db.digest(b.device_secret),)).fetchone()
    if existing:
        return {'request_id':existing['id'],'short_code':existing['id'],'status':existing['status']}
    cutoff=(datetime.now(db.LIMA)-timedelta(hours=1)).isoformat()
    if conn.execute('SELECT count(*) FROM devices WHERE created>?',(cutoff,)).fetchone()[0]>=20:
        raise service.RuleError('rate_limit','Demasiadas solicitudes. Intenta más tarde.',429)
    request_id=secrets.token_hex(5)
    conn.execute('INSERT INTO devices VALUES (?,?,?,?,?,?,?,?,?)',(request_id,db.digest(b.device_secret),b.display_name,b.device_label,'pending',db.now(),None,None,None))
    conn.commit()
    return {'request_id':request_id,'short_code':request_id,'status':'pending'}

@app.get('/v1/enroll/{request_id}')
def enrollment_status(request_id:str,d=Depends(device)):
    if request_id!=d['id']:
        raise service.RuleError('unauthorized','Solicitud no autorizada.',403)
    if d['status']=='pending' and d['created'] < (datetime.now(db.LIMA)-timedelta(days=1)).isoformat():
        raise service.RuleError('expired','Solicitud vencida. Reinstala y solicita aprobación.',403)
    return {'status':d['status']}

@app.post('/v1/chats/search')
def search(b:Search,d=Depends(approved),conn=Depends(connection)):
    return service.search(conn,api,d,b.phone)

@app.post('/v1/chats/{ticket_id}/take')
def take(ticket_id:str,b:Take,d=Depends(approved),conn=Depends(connection)):
    if not re.fullmatch('[A-Za-z0-9-]{1,80}',ticket_id):
        raise service.RuleError('invalid_ticket','Chat inválido.')
    with take_lock:
        return service.take(conn,api,d,ticket_id,b.snapshot)

if __name__=='__main__':
    import uvicorn
    uvicorn.run('server.app:app',host=os.getenv('APP_HOST','127.0.0.1'),port=int(os.getenv('APP_PORT','8765')))

