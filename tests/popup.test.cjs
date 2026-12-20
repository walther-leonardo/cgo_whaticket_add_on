const {test}=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const source=fs.readFileSync('extension/popup.js','utf8');
const settle=async()=>{for(let i=0;i<12;i++) await new Promise(setImmediate);};
function setup(){
  const nodes=new Map(), calls=[]; let storage={},approved=false,revoked=false,fail=false,tabs=0;
  const node=id=>{if(!nodes.has(id)) nodes.set(id,{hidden:true,value:'',textContent:'',disabled:false,children:[],replaceChildren(){this.children=[];},append(c){this.children.push(c);}});return nodes.get(id);};
  const context=vm.createContext({document:{getElementById:node,querySelectorAll:()=>[...nodes.values()],createElement:()=>({})},
    chrome:{storage:{local:{get:async()=>storage,set:async data=>{storage={...storage,...data};}}},tabs:{create:()=>{tabs++;throw Error('No abrir tabs');}}},
    window:{open:()=>{tabs++;throw Error('No abrir tabs');}},
    crypto:require('node:crypto').webcrypto,Uint8Array,btoa,AbortSignal,
    fetch:async(url,opts)=>{
      if(fail) throw new Error('Failed to fetch');
      const path=new URL(url).pathname; const body=opts.body?JSON.parse(opts.body):null;calls.push({path,body});
      let status=200,data={};
      if(path==='/v1/enroll') data={request_id:'synthetic-request',status:'pending'};
      else if(revoked){status=401;data={message:'Instalación no autorizada.'};}
      else if(path.startsWith('/v1/enroll/')) data={status:approved?'approved':'pending'};
      else if(path.endsWith('/search')) data={matches:[{ticket_id:'synthetic-ticket',snapshot:'synthetic-snapshot',contact_name:'Contacto de prueba',phone:'51900000000',connection_name:'Conexión de prueba',status:'open',owner_name:'Origen de prueba',queue_name:'Departamento de prueba',destination_name:'Destino de prueba',destination_queue_name:'Departamento de prueba',transferable:true}]};
      else if(path.endsWith('/take')) data={result:'success',message:'Chat asignado y verificado.'};
      return {ok:status===200,json:async()=>data};
    }});
  vm.runInContext(source,context);
  return {node,calls,approve:()=>approved=true,revoke:()=>revoked=true,fail:()=>fail=true,tabs:()=>tabs,
    async enroll(){await settle();node('name').value='Prueba';node('enroll').onsubmit({preventDefault(){}});await settle();},
    async search(){node('phone').value='900000000';node('search').onsubmit({preventDefault(){}});await settle();},
    async approved(){await this.enroll();approved=true;node('refresh').onclick();await settle();}};
}
test('alta, aprobación y credencial propia; sin pestañas',async()=>{const p=setup();await p.enroll();assert.match(p.node('notice').textContent,/pendiente/);assert.equal(p.calls[0].body.device_secret.length,43);p.approve();p.node('refresh').onclick();await settle();assert.equal(p.node('search').hidden,false);assert.equal(p.tabs(),0);});
test('búsqueda, selección y cancelación no transfieren; nombres legibles',async()=>{const p=setup();await p.approved();await p.search();p.node('results').children[0].onclick();assert.match(p.node('details').textContent,/Destino de prueba/);assert.match(p.node('details').textContent,/En atención/);assert.equal(p.calls.filter(c=>c.path.endsWith('/take')).length,0);p.node('cancel').onclick();assert.equal(p.node('confirm').hidden,true);assert.equal(p.tabs(),0);});
test('confirmación envía solo snapshot y muestra resultado',async()=>{const p=setup();await p.approved();await p.search();p.node('results').children[0].onclick();p.node('take').onclick();await settle();const take=p.calls.find(c=>c.path.endsWith('/take'));assert.deepEqual(Object.keys(take.body),['snapshot']);assert.match(p.node('notice').textContent,/verificado/);assert.equal(p.node('results').children.length,0);assert.equal(p.tabs(),0);});
test('fallo de red se comunica en español',async()=>{const p=setup();await p.approved();p.fail();await p.search();assert.match(p.node('notice').textContent,/No se pudo conectar/);assert.equal(p.tabs(),0);});
test('revocación impide continuar búsqueda',async()=>{const p=setup();await p.approved();p.revoke();await p.search();assert.match(p.node('notice').textContent,/no autorizada/);assert.equal(p.node('results').children.length,0);});
