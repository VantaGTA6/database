'use strict';
const $=id=>document.getElementById(id);
const cats={peds:{label:'Peds',category:'characters',description:'Named characters, NPCs and animals. Official depiction does not establish a runtime ped model.'},vehicles:{label:'Vehicles',category:'vehicles',description:'Official vehicle labels and community catalog names and classes. Community listings do not establish technical model identity.'},weapons:{label:'Weapons',category:'weapons',description:'Fictional in-game items only. Community catalog names and classes, and verified identifiers where available; no real-world weapon data or instructions.'}};
const pedKinds={character:'Characters',npc:'NPCs',animal:'Animals'};
const recordTypes={'named-character':'Named character','observed-npc':'Observed NPC','observed-animal':'Observed animal','technical-ped-model':'Technical ped model','community-catalog-label':'Community catalog entry','community-vehicle-label':'Community vehicle label','official-vehicle-label':'Official vehicle label'};
const sectionFor=r=>Object.keys(cats).find(k=>cats[k].category===r.category);
const detailURL=r=>'#/'+sectionFor(r)+'/'+r.slug;
let active='peds';
const sectionRecords=()=>records.filter(r=>r.category===cats[active].category);
const kindFor=r=>active==='peds'?r.pedKind:r.gameClass;
function configureSection(key){
 if(key!==active){$('search').value='';$('confidence').value='';$('record-type').value='';}
 active=key;
 $('catalog-title').textContent=cats[key].label;
 $('catalog-description').textContent=cats[key].description;
 $('kind-label').textContent=key==='peds'?'Ped type':'In-game class';
 const communityOption=$('confidence').querySelector('option[value="community-corroborated"]');if(communityOption)communityOption.textContent=key==='vehicles'?'Community listings':'Community corroborated';
 $('record-type-wrap').hidden=key!=='peds';
 $('record-type').replaceChildren(new Option('All record types',''));
 if(key==='peds'){for(const [k,label] of Object.entries(recordTypes))$('record-type').append(new Option(label,k));}
 const confidence=$('confidence'); const prior=confidence.querySelector('option[value="community-listed"]'); if(prior)prior.remove(); if(key!=='peds')confidence.append(new Option('Single-source catalog','community-listed'));
 const old=$('category').value;
 $('category').replaceChildren(new Option(key==='peds'?'All ped types':'All classes',''));
 if(key==='peds'){for(const [k,label] of Object.entries(pedKinds))$('category').append(new Option(label,k));}
 else{for(const k of [...new Set(sectionRecords().map(r=>r.gameClass).filter(Boolean))].sort())$('category').append(new Option(k,k));}
 if([...$('category').options].some(o=>o.value===old))$('category').value=old;
 $('json-export').href='exports/'+key+'.json';$('csv-export').href='exports/'+key+'.csv';
 for(const a of document.querySelectorAll('nav a[href^="#/"]')){if(a.getAttribute('href')==='#/'+key)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');}
}
const norm=s=>String(s??'').normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f']/g,'');
const node=(tag,text,cls)=>{const el=document.createElement(tag);if(text!==undefined)el.textContent=text;if(cls)el.className=cls;return el};
const link=(text,href)=>{const a=node('a',text);a.href=href;return a};
let records=[],refs=[];
const show=id=>['catalog','detail','references'].forEach(x=>$(x).hidden=x!==id);
function filters(){
 const query=norm($('search').value.trim()),cat=$('category').value,conf=$('confidence').value;
 const recordType=active==='peds'?$('record-type').value:'';
 return sectionRecords().filter(r=>(!cat||kindFor(r)===cat)&&(!recordType||r.recordType===recordType)&&(!conf||r.evidenceLevel===conf)&&(!query||[r.displayName,r.description,r.recordType,...r.aliases,...(r.communityReferences??[]).map(ref=>ref.locator),r.internalName,r.hash?.value].some(x=>norm(x).includes(query))));
}
function render(){
 const rows=filters();$('count').textContent=rows.length+' record'+(rows.length===1?'':'s');$('results').replaceChildren();
 for(const button of $('categories').children)button.setAttribute('aria-pressed',String(button.dataset.category===active));
 if(!rows.length){const empty=node('div',undefined,'empty');empty.append(node('h3',sectionRecords().length?'No matching records':'No verified '+cats[active].label.toLowerCase()+' records yet'),node('p',sectionRecords().length?'Try another search or filter.':'This catalog is intentionally empty until suitable public evidence is reviewed.'));$('results').append(empty);return;}
 for(const r of rows){const card=node('article'),h=node('h3');h.append(link(r.displayName,detailURL(r)));card.append(node('span',(recordTypes[r.recordType]??r.recordType)+' ? '+r.evidenceLevel,'tag'),h,node('p',r.description),node('p',r.category!=='characters'?'In-game class: '+(r.gameClass??'Not verified'):'Ped type: '+pedKinds[r.pedKind]),node('p',r.internalName??'Technical identifier not verified'));vehiclePhoto(card,r);$('results').append(card);}
}
function detail(r){
 const out=$('detail');out.replaceChildren(link('Back to catalog','#/'+(r?sectionFor(r):active)));
 const card=node('article',undefined,'detail');out.append(card);
 if(!r){card.append(node('h2','Record not found'),node('p','This catalog URL does not match an audited record.'));return;}
 card.append(node('span',(recordTypes[r.recordType]??r.recordType)+' ? '+r.evidenceLevel,'tag'),node('h2',r.displayName),node('p','Catalog ID: '+r.id+' (not a game model identifier)'),node('p',r.description));vehiclePhoto(card,r);
 const dl=node('dl');
 function field(label,value,copy){dl.append(node('dt',label));const dd=node('dd',value??'Not verified');if(copy&&value){const btn=node('button','Copy identifier');btn.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(value);btn.textContent='Copied';}catch{btn.textContent='Copy failed';}});dd.append(' ',btn);}dl.append(dd);}
 field('Record type',recordTypes[r.recordType]??r.recordType);if(r.category!=='characters')field('In-game class',r.gameClass);else field('Ped type',pedKinds[r.pedKind]);field('Aliases',r.aliases.join(', ')||null);field('Internal name',r.internalName,true);field('Hash',r.hash?.value,true);field('Hash type',r.hash?.type);field('Hash algorithm',r.hash?.algorithm);field('Game version',r.gameVersion);field('Availability',r.availability);field('Presence',r.presence.status);field('Technical identification',r.technicalIdentification?.status);field('Tool compatibility',r.toolCompatibility?.status);field('Rights',r.rights.note);card.append(dl);
 function evidence(title,items){card.append(node('h3',title));const ul=node('ul');for(const e of items??[]){const li=node('li');li.append(link(e.locator,e.url),node('p',e.level+' ? '+e.accessedAt+' ? supports: '+e.supports.join(', ')));ul.append(li);}if(!ul.children.length)ul.append(node('li','No evidence recorded.'));card.append(ul);}
 evidence(r.presence.status==='community-listed'?'Community listings (not official evidence)':'Presence and display name evidence',r.presence.evidence);evidence('Technical identification evidence',r.technicalIdentification?.evidence);evidence('Compatibility evidence',r.toolCompatibility?.evidence);
 if(r.communityReferences?.length){
   card.append(node('h3','Community references (not official evidence)'));
   const ul=node('ul');
   for(const ref of r.communityReferences){
     const li=node('li');li.append(link(ref.locator,ref.url),node('p',ref.note+' - '+ref.accessedAt));ul.append(li);
   }
   card.append(ul);
 }
}
function route(){const path=location.hash.slice(1)||'/';if(path==='/references'){show('references');return;}if(path.startsWith('/entity/')){show('detail');detail(records.find(r=>r.id===path.slice(8)));return;}const [,key,slug,...rest]=path.split('/');if(path==='/'){configureSection('peds');show('catalog');render();return;}if(Object.hasOwn(cats,key)&&!rest.length){configureSection(key);if(slug){show('detail');detail(sectionRecords().find(r=>r.slug===slug));}else{show('catalog');render();}return;}show('detail');detail(null);}
let photos={};
function vehiclePhoto(card,r){
 if(!photos[r.id])return;
 const img=node('img'),fig=node('figure');
 img.alt=r.displayName;img.style.cssText='display:block;width:100%;max-height:440px;object-fit:contain;border-radius:10px';
 fig.style.margin='0 0 1rem';fig.hidden=true;
 img.onload=()=>fig.hidden=false;img.onerror=()=>fig.remove();
 img.loading='eager';img.src=photos[r.id];
 fig.append(img,link('Image credit ? GTABase','https://www.gtabase.com/pt/gta-6/veiculos/'));card.prepend(fig);
}
async function init(){try{const get=async path=>{const res=await fetch(path);if(!res.ok)throw Error(path);return res.json()};photos=await get('data/photos.json').catch(()=>({}));const [data,referenceData]=await Promise.all([get('data/entities.json'),get('data/references.json')]);records=data.records.filter(r=>r.evidenceLevel!=='unverified');refs=referenceData;
for(const [key,section] of Object.entries(cats)){const b=node('button',undefined,'cat');b.dataset.category=key;b.append(node('span',String(records.filter(r=>r.category===section.category).length)),node('strong',section.label),node('div',records.some(r=>r.category===section.category)?'Catalog entries':'Awaiting evidence'));b.onclick=()=>{location.hash='/'+key};$('categories').append(b);}
for(const r of refs){const a=node('article');const h=node('h3');h.append(link(r.name,r.url));a.append(h,node('p',r.note),node('p',r.rights+' · '+r.accessedAt));$('reference-list').append(a);}
$('search').addEventListener('input',render);$('category').addEventListener('change',render);$('confidence').addEventListener('change',render);$('record-type').addEventListener('change',render);window.addEventListener('hashchange',route);route();
}catch(e){$('error').hidden=false;$('error').textContent='Catalog could not load. Serve this build over HTTP.';console.error(e);}}
init();