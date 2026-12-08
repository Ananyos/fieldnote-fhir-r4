const el=id=>document.getElementById(id);
const node=(tag,text='')=>Object.assign(document.createElement(tag),{textContent:text});
const views=['Mapping','Source event','FHIR JSON'];
let entries=[], selected, resource, tab='Mapping', readVersion=0, queryVersion=0;
const expanded=new Set();

async function get(path,purpose='education'){
  const response=await fetch(path,{headers:{Authorization:'Bearer local-demo','X-Purpose':purpose}});
  return [response.status,await response.json()];
}
function label(e){
  if(e.resource_type==='Observation')return e.payload.code==='85354-9'?'Blood pressure':'Blood glucose';
  return {Patient:'Patient registration',Encounter:'Outpatient visit',Condition:'Recorded diagnosis'}[e.resource_type];
}
function timelineRow(x){
  const e=x.event,p=e.payload,b=node('button');
  b.className='row'+(selected===x?' active':'');
  b.setAttribute('aria-current',selected===x?'true':'false');
  const time=node('small',e.occurred_at.slice(11,16)), field=node('span',label(e));
  const detail=e.resource_type==='Patient'?e.occurred_at.slice(0,10):p.systolic!==undefined?p.systolic+' / '+p.diastolic+' mmHg':p.value!==undefined?p.value+' '+p.unit:p.code||'';
  if(detail)field.append(node('small',detail));
  b.append(time,field);b.onclick=()=>pick(x);return b;
}
function rows(){
  const list=entries.filter(x=>x.event.person_uid===el('patient').value)
    .sort((a,b)=>Date.parse(a.event.occurred_at)-Date.parse(b.event.occurred_at));
  const box=el('rows');box.replaceChildren();
  for(const x of list.filter(x=>x.event.resource_type==='Patient'))box.append(timelineRow(x));
  for(const visit of list.filter(x=>x.event.resource_type==='Encounter')){
    const id=visit.event.event_uid, group=node('details'),head=node('summary');
    group.open=expanded.has(id);group.className='visit';
    head.append(node('strong',visit.event.occurred_at.slice(0,10)),node('small','Outpatient visit · '+id));
    group.append(head,timelineRow(visit));
    for(const x of list.filter(x=>x.event.payload.encounter===id))group.append(timelineRow(x));
    group.ontoggle=()=>{if(group.isConnected){if(group.open)expanded.add(id);else expanded.delete(id)}};
    box.append(group);
  }
}
async function pick(x){
  if(!x)return;
  const turn=++readVersion;selected=x;resource=null;
  const visit=x.event.payload.encounter||(x.event.resource_type==='Encounter'&&x.event.event_uid);
  if(visit)expanded.add(visit);
  rows();el('tabs').replaceChildren();el('content').replaceChildren();el('trace').textContent='';el('kind').textContent='';
  try{
    const [code,r]=await get('/fhir/'+x.key);
    if(turn!==readVersion)return;
    if(code!==200)throw Error('Read unavailable');
    resource=r;el('kind').textContent=r.resourceType+' / '+r.id;el('title').textContent=label(x.event);
    el('trace').textContent=x.event.event_uid+'   →   '+x.key;display();
  }catch(err){if(turn===readVersion)el('title').textContent=err.message}
}
function display(){
  if(!resource)return;
  const e=selected.event,r=resource,p=e.payload,c=el('content');c.replaceChildren();el('tabs').replaceChildren();
  for(const t of views){
    const b=node('button',t);b.setAttribute('aria-pressed',t===tab);
    b.onclick=()=>{tab=t;display()};el('tabs').append(b);
  }
  if(tab!=='Mapping'){c.append(node('pre',JSON.stringify(tab==='Source event'?e:r,null,2)));return}
  const grid=node('table');grid.className='fields';
  const header=grid.createTHead().insertRow();
  for(const name of ['Source event','FHIR resource'])header.append(node('th',name));
  const body=grid.createTBody();
  function pair(source,input,target,output,ref){
    const tr=body.insertRow(),left=tr.insertCell(),right=tr.insertCell();
    left.append(node('small',source),node('span',String(input)));
    right.append(node('small',target));
    if(ref){
      const link=node('button',output);link.className='reference';
      link.onclick=()=>pick(entries.find(x=>x.key===ref));right.append(link);
    }else right.append(node('span',String(output)));
  }
  pair('event_uid',e.event_uid,'identifier[0].value',r.identifier[0].value);
  pair('person_uid',e.person_uid,r.subject?'subject.reference':'id',r.subject?.reference||r.id,r.subject?.reference);
  if(r.encounter)pair('payload.encounter',p.encounter,'encounter.reference',r.encounter.reference,r.encounter.reference);
  if(r.name)pair('payload.alias',p.alias,'name[0].text',r.name[0].text);
  if(r.status)pair('payload.status',p.status,'status',r.status);
  if(r.class)pair('payload.visit_class',p.visit_class,'class.code',r.class.code);
  if(r.code)pair('payload.code',p.code,'code.coding[0]',r.code.coding[0].code+' · '+r.code.coding[0].display);
  if(r.period||r.effectiveDateTime)pair('occurred_at',e.occurred_at,r.period?'period.start':'effectiveDateTime',r.period?.start||r.effectiveDateTime);
  if(r.recordedDate)pair('recorded_at',e.recorded_at,'recordedDate',r.recordedDate);
  for(const [i,part] of (r.component||[]).entries()){
    const code=part.code.coding[0].code,key={'8480-6':'systolic','8462-4':'diastolic'}[code];
    pair('payload.'+key,p[key]+' '+p.unit,'component['+i+'] · '+code,part.valueQuantity.value+' '+part.valueQuantity.code);
  }
  if(r.valueQuantity)pair('payload.value / unit',p.value+' '+p.unit,'valueQuantity',r.valueQuantity.value+' '+r.valueQuantity.code);
  c.append(grid);
}
function change(){
  ++queryVersion;el('result').hidden=true;el('status').textContent='';
  const list=entries.filter(x=>x.event.person_uid===el('patient').value);
  pick(list.find(x=>x.event.resource_type==='Observation')||list[0]);
}
async function query(p){
  const turn=++queryVersion;
  try{
    const [s,j]=await get('/fhir/Observation?patient='+encodeURIComponent(el('patient').value),p);
    if(turn!==queryVersion)return;
    el('status').textContent='HTTP '+s+' · '+(s===200?j.total+' permitted observations':j.issue[0].diagnostics);
    el('result').hidden=false;el('result').textContent=JSON.stringify(j,null,2);
  }catch{if(turn===queryVersion)el('status').textContent='Query unavailable'}
}
async function evidence(){
  const box=el('evidence');
  try{
    const [status,v]=await get('/explorer/validation');
    if(status!==200||v.state==='unavailable')throw Error();
    box.replaceChildren(node('p',v.validator+' · '+v.date+' · External terminology disabled'));
    box.append(node('strong',v.state==='matched'?'Export matches validated bundle':'Export changed since validation'));
    const counts=node('p',(v.counts.fatal||0)+' fatal · '+(v.counts.error||0)+' errors · '+(v.counts.warning||0)+' warnings · '+(v.counts.information||0)+' informational (saved run)');
    const details=node('details');details.append(node('summary','Warnings and checksums'));
    const ul=node('ul');for(const [msg,n] of Object.entries(v.warnings))ul.append(node('li',n+' × '+msg));
    details.append(ul,node('small','Validated SHA-256'),node('code',v.bundle_sha256),node('small','Current export SHA-256'),node('code',v.current_sha256));box.append(counts,details);
  }catch{box.textContent='Saved validation evidence unavailable.'}
}
el('allow').onclick=()=>query('education');el('deny').onclick=()=>query('research');el('patient').onchange=change;
(async()=>{
 const [s,list]=await get('/explorer/events');if(s!==200)throw Error('Timeline unavailable');
 entries=list;el('count').textContent=list.length;
 for(const x of list.filter(x=>x.event.resource_type==='Patient'))el('patient').add(new Option(x.event.payload.alias,x.event.person_uid));
 if(list.length)change();else el('title').textContent='No permitted records';
 await evidence();
})().catch(err=>el('title').textContent=err.message);

