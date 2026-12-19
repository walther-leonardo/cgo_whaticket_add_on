"""Prueba explícita de resuelto en chat autorizado. La reapertura crea historial."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv
from server.whaticket_client import Whaticket, UpstreamError
from server.service import phone


def main():
    p=argparse.ArgumentParser();p.add_argument('--state',required=True,type=Path);p.add_argument('--user-id',required=True);args=p.parse_args()
    load_dotenv(Path(__file__).resolve().parents[1]/'.env')
    saved=json.loads(args.state.read_text()); initial=saved['tickets'][0]
    if len(saved['tickets'])!=1 or initial['status']!='open' or not initial['userId']: p.error('Precondiciones no válidas')
    api=Whaticket(); tid=initial['id']; current=api.ticket(tid)
    keys=('status','userId','queueId')
    if phone(current['contact']['number'])!=saved['phone'] or any(current.get(k)!=initial.get(k) for k in keys): p.error('Estado inicial cambió; detener')
    resolved_attempted=False
    try:
        resolved_attempted=True
        api.request('POST',f'/tickets/{tid}/resolve',json={'disableFarewell':True,'disableCsat':True})
        closed=api.ticket(tid)
        if closed['status']!='closed': raise RuntimeError('Cierre no verificado')
        print('RESOLVE_VERIFIED_WITHOUT_FAREWELL_CSAT')
        try:
            api.request('POST',f'/tickets/{tid}/transfer',json={'userId':args.user_id,'queueId':initial['queueId']})
        except UpstreamError as e:
            print('RESOLVED_TRANSFER_REJECTED',e.code)
        result=api.ticket(tid)
        if result['status']=='closed' and result.get('userId')==args.user_id and result.get('queueId')==initial['queueId']:
            print('RESOLVED_TRANSFER_PRESERVES_CLOSED_OK')
        else:
            print('RESOLVED_TRANSFER_NOT_SUPPORTED_OR_NOT_VERIFIED; remain disabled')
    finally:
        if resolved_attempted:
            current=api.ticket(tid)
            if current.get('userId') not in (None,initial['userId'],args.user_id) or current.get('queueId')!=initial['queueId']:
                raise RuntimeError('Cambio inesperado; detener restauración automática')
            if current['status']=='closed':
                api.request('POST',f'/tickets/{tid}/assign',json={'userId':initial['userId']})
            elif current['status']=='open' and current.get('userId')!=initial['userId']:
                api.request('POST',f'/tickets/{tid}/transfer',json={'userId':initial['userId'],'queueId':initial['queueId']})
            final=api.ticket(tid)
            if any(final.get(k)!=initial.get(k) for k in keys): raise RuntimeError('Restauración NO verificada')
            print('RESTORED_OWNER_QUEUE_OPEN_OK; reopening creates irreversible conversation history')

if __name__=='__main__': main()
