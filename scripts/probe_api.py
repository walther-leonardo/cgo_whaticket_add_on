"""Consulta privada de precondiciones; no realiza mutaciones."""
import argparse
import json
import tempfile
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv
from server.whaticket_client import Whaticket, UpstreamError
from server.service import phone, RuleError


def main():
    p=argparse.ArgumentParser();p.add_argument('--phone',required=True);args=p.parse_args()
    load_dotenv(Path(__file__).resolve().parents[1]/'.env')
    api=Whaticket()
    try:
        me=api.request('GET','/me')
        print('GET_ME_OK; campos:',','.join(me.keys()))
        print('Permisos:',json.dumps(me.get('permissions',[])))
        users=api.request('GET','/users')['users']
        queues=api.request('GET','/queues')['queues']
        matches=[]
        for t in api.tickets(phone(args.phone)):
            try:
                if phone(t.get('contact',{}).get('number',''))==phone(args.phone): matches.append(t)
            except RuleError: pass
        private={'phone':phone(args.phone),'tickets':[{k:t.get(k) for k in ('id','status','userId','queueId','connectionExternalId','updatedAt')} | {'contact':{'number':t['contact']['number']}} for t in matches]}
        folder=Path(tempfile.mkdtemp(prefix='whaticket-private-'))
        (folder/'preconditions.json').write_text(json.dumps(private),encoding='utf-8')
        print('PRIVATE_STATE',str(folder/'preconditions.json'))
        names={u['id']:u['name'] for u in users}; qnames={q['id']:q['name'] for q in queues}
        print('EXACT_MATCHES',len(matches))
        for i,t in enumerate(matches):
            print('CHAT',i,'status',t.get('status'),'owner',names.get(t.get('userId'),'Sin asignar'),'queue',qnames.get(t.get('queueId'),'Sin departamento'),'connection_present',bool(t.get('connectionExternalId')))
    except UpstreamError as e:
        print('ERROR',e.code);raise SystemExit(1)

if __name__=='__main__': main()
