const BASE = 'https://whaticket-addon.waltherlabs.com';
const $ = id => document.getElementById(id);
let config, selected, busy = false;
const states = {open:'En atención', pending:'En espera', closed:'Resuelto'};
async function request(path, body) {
  let response;
  try { response = await fetch(BASE + path, {method:body ? 'POST':'GET', headers:{'Content-Type':'application/json',Authorization:'Device '+config.secret}, ...(body ? {body:JSON.stringify(body)}:{}),signal:AbortSignal.timeout(35000)}); }
  catch { throw new Error('No se pudo conectar con el servicio. Comprueba que esté encendido y vuelve a intentar.'); }
  let data;
  try { data=await response.json(); } catch { throw new Error('El servicio devolvió una respuesta no válida. Solicita revisión.'); }
  if(!response.ok) throw new Error((data.message || 'Error del servicio.')+(data.reference?' Referencia: '+data.reference:''));
  return data;
}
async function run(fn) {
  if(busy) return;
  busy=true; document.querySelectorAll('button').forEach(b=>b.disabled=true);
  try { await fn(); } catch(e) { $('notice').textContent=e.message || 'Servicio no disponible.'; }
  finally {busy=false;document.querySelectorAll('button').forEach(b=>b.disabled=false);}
}
async function status() {
  const data=await request('/v1/enroll/'+config.id);
  $('refresh').hidden=data.status==='approved'; $('search').hidden=data.status!=='approved';
  $('notice').textContent=data.status==='approved'?'Instalación aprobada.':'Aprobación pendiente. Código: '+config.id;
}
$('enroll').onsubmit=e=>{e.preventDefault();run(async()=>{
  const data=await request('/v1/enroll',{display_name:$('name').value.trim(),device_label:'Chrome',device_secret:config.secret});
  config.id=data.request_id; await chrome.storage.local.set({config}); $('enroll').hidden=true; await status();
});};
$('refresh').onclick=()=>run(status);
$('search').onsubmit=e=>{e.preventDefault();run(async()=>{
  $('confirm').hidden=true; $('results').replaceChildren();
  const data=await request('/v1/chats/search',{phone:$('phone').value});
  $('notice').textContent=data.matches.length?'Elige un chat para confirmar.':'No se encontró un chat';
  for(const match of data.matches){
    const button=document.createElement('button');
    button.textContent=[match.contact_name,match.phone,match.connection_name,states[match.status] || 'Estado no compatible',match.owner_name,match.queue_name,match.reason].filter(Boolean).join(' · ');
    button.onclick=()=>{if(busy) return; selected=match;$('details').textContent=button.textContent+'\nDestino: '+match.destination_name+' / '+match.destination_queue_name;$('confirm').hidden=false;$('take').hidden=!match.transferable;};
    $('results').append(button);
  }
});};
$('cancel').onclick=()=>{$('confirm').hidden=true;};
$('take').onclick=()=>run(async()=>{
  if(!selected || !selected.transferable) return;
  const data=await request('/v1/chats/'+encodeURIComponent(selected.ticket_id)+'/take',{snapshot:selected.snapshot});
  $('notice').textContent=data.message; $('confirm').hidden=true; $('results').replaceChildren();
});
run(async()=>{
  config=(await chrome.storage.local.get('config')).config;
  if(!config){const bytes=crypto.getRandomValues(new Uint8Array(32));config={secret:btoa(String.fromCharCode(...bytes)).replaceAll('+','-').replaceAll('/','_').replaceAll('=','')};await chrome.storage.local.set({config});}
  if(config.id) await status(); else $('enroll').hidden=false;
});
