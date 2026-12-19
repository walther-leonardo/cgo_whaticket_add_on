import argparse
import csv
from contextlib import closing
from datetime import datetime, timedelta
from dotenv import load_dotenv
from . import db
from .whaticket_client import Whaticket

def main():
    load_dotenv()
    p=argparse.ArgumentParser(description='Administración local Whaticket add-on')
    sub=p.add_subparsers(dest='command',required=True)
    for cmd in ('pending','devices','check-api'): sub.add_parser(cmd)
    a=sub.add_parser('approve'); a.add_argument('request_id'); a.add_argument('--user-id',required=True); a.add_argument('--role',choices=['operator','admin'],required=True); a.add_argument('--queue-id')
    r=sub.add_parser('revoke'); r.add_argument('device_id')
    e=sub.add_parser('export-audit'); e.add_argument('--output',required=True)
    args=p.parse_args()
    with closing(db.connect()) as conn:
        if args.command=='check-api':
            Whaticket().request('GET','/me'); print('Credencial válida; revisar permisos con una prueba controlada.'); return
        if args.command in ('pending','devices'):
            rows=conn.execute('SELECT id,name,label,status,user_id,role,queue_id FROM devices'+(" WHERE status='pending'" if args.command=='pending' else ''))
            for row in rows: print(dict(row))
        elif args.command=='approve':
            row=conn.execute('SELECT * FROM devices WHERE id=?',(args.request_id,)).fetchone()
            if not row or row['status']!='pending' or row['created']<(datetime.now(db.LIMA)-timedelta(days=1)).isoformat(): p.error('Solicitud inexistente, vencida o ya procesada')
            api=Whaticket()
            users=api.request('GET','/users')['users']
            user=next((u for u in users if u['id']==args.user_id and u.get('isActive')),None)
            if not user: p.error('Usuario activo no encontrado')
            if args.role=='operator':
                queues=[q['id'] for q in user.get('queues',[])]
                if queues!=[args.queue_id]: p.error('El operador debe tener exactamente el único departamento indicado')
                api.request('GET','/queues/'+args.queue_id)
            elif args.queue_id: p.error('Admin conserva departamento; omite --queue-id')
            conn.execute("UPDATE devices SET status='approved',user_id=?,role=?,queue_id=? WHERE id=?",(args.user_id,args.role,args.queue_id,args.request_id)); conn.commit(); print('Aprobado')
        elif args.command=='revoke':
            if conn.execute("UPDATE devices SET status='revoked' WHERE id=?",(args.device_id,)).rowcount!=1: p.error('Instalación no encontrada')
            conn.commit(); print('Revocado')
        elif args.command=='export-audit':
            db.prune(conn)
            rows=conn.execute('SELECT * FROM transfer_audit ORDER BY created')
            with open(args.output,'w',encoding='utf-8-sig',newline='') as f:
                writer=csv.writer(f); writer.writerow([d[0] for d in rows.description])
                for row in rows:
                    writer.writerow(["'"+v if isinstance(v,str) and v.startswith(('=','+','-','@','\t','\r')) else v for v in row])
            print('CSV exportado')

if __name__=='__main__': main()
