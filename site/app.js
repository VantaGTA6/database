'use strict';
const $=id=>document.getElementById(id);
const cats={vehicles:'Vehicles',characters:'Peds / Characters',objects:'Props / Objects',clothing:'Clothing',locations:'Locations'};
const norm=s=>String(s??'').normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f']/g,'');
const node=(tag,text,cls)=>{const el=document.createElement(tag);if(text!==undefined)el.textContent=text;if(cls)el.className=cls;return el};
const link=(text,href)=>{const a=node('a',text);a.href=href;return a};
let records=[],refs=[];
const show=id=>['catalog','detail','references'].forEach(x=>$(x).hidden=x!==id);
function filters(){const query=norm($('search').value.trim());const cat=$('category').value;const conf=$('confidence').value;
return records.filter(r=>(!cat||r.category===cat)&&(!conf||r.evidenceLevel===conf)&&(!query||[r.displayName,...r.aliases,r.internalName,r.hash?.value].some(x=>norm(x).includes(query))));}
function render(){const rows=filters();$('count').textContent=rows.length+' record'+(rows.length===1?'':'s');$('results').replaceChildren();
for(const button of $('categories').children)button.setAttribute('aria-pressed',String(button.dataset.category===$('category').value));
if(!rows.length){const empty=node('div',undefined,'empty');empty.append(node('h3','No matching records'),node('p','Try another search or filter. Empty categories have no audited entries yet.'));$('results').append(empty);return;}
for(const r of rows){const card=node('article');const h=node('h3');h.append(link(r.displayName,'#/entity/'+r.id));card.append(node('span',cats[r.category]+' · '+r.evidenceLevel,'tag'),h,node('p',r.internalName??'Technical identifier not verified'),node('p','Presence: '+r.presence.status));$('results').append(card);}}
function detail(r){const out=$('detail');out.replaceChildren(link('← Back to catalog','#/'));const card=node('article',undefined,'detail');out.append(card);
if(!r){card.append(node('h2','Record not found'),node('p','This catalog URL does not match an audited record.'));return;}
card.append(node('span',cats[r.category]+' · '+r.evidenceLevel,'tag'),node('h2',r.displayName),node('p','Catalog ID: '+r.id+' (not a game model identifier)'));
const dl=node('dl');function field(label,value,copy){dl.append(node('dt',label));const dd=node('dd',value??'Not verified');if(copy&&value){const btn=node('button','Copy identifier');btn.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(value);btn.textContent='Copied';}catch{btn.textContent='Copy failed';}});dd.append(' ',btn);}dl.append(dd);}
field('Aliases',r.aliases.join(', ')||null);field('Internal name',r.internalName,true);field('Hash',r.hash?.value,true);field('Hash type',r.hash?.type);field('Hash algorithm',r.hash?.algorithm);field('Game version',r.gameVersion);field('Availability',r.availability);field('Presence',r.presence.status);field('Technical identification',r.technicalIdentification?.status);field('Tool compatibility',r.toolCompatibility?.status);field('Rights',r.rights.note);card.append(dl);
function evidence(title,items){card.append(node('h3',title));const ul=node('ul');for(const e of items??[]){const li=node('li');li.append(link(e.locator,e.url),node('p',e.level+' · '+e.accessedAt+' · supports: '+e.supports.join(', ')));ul.append(li);}if(!ul.children.length)ul.append(node('li','No evidence recorded.'));card.append(ul);}
evidence('Presence and display name evidence',r.presence.evidence);evidence('Technical identification evidence',r.technicalIdentification?.evidence);evidence('Compatibility evidence',r.toolCompatibility?.evidence);}
function route(){const path=location.hash.slice(1)||'/';if(path==='/references'){show('references');return;}if(path.startsWith('/entity/')){show('detail');detail(records.find(r=>r.id===path.slice(8)));return;}show('catalog');render();}
async function init(){try{const get=async path=>{const res=await fetch(path);if(!res.ok)throw Error(path);return res.json()};const [data,referenceData]=await Promise.all([get('data/entities.json'),get('data/references.json')]);records=data.records.filter(r=>r.evidenceLevel!=='unverified');refs=referenceData;
for(const [key,label] of Object.entries(cats)){$('category').append(new Option(label,key));const b=node('button',undefined,'cat');b.dataset.category=key;b.append(node('span',String(records.filter(r=>r.category===key).length)),node('strong',label),node('div',records.some(r=>r.category===key)?'Audited entries':'Awaiting evidence'));b.onclick=()=>{$('category').value=$('category').value===key?'':key;render()};$('categories').append(b);}
for(const r of refs){const a=node('article');const h=node('h3');h.append(link(r.name,r.url));a.append(h,node('p',r.note),node('p',r.rights+' · '+r.accessedAt));$('reference-list').append(a);}
$('search').addEventListener('input',render);$('category').addEventListener('change',render);$('confidence').addEventListener('change',render);window.addEventListener('hashchange',route);route();
}catch(e){$('error').hidden=false;$('error').textContent='Catalog could not load. Serve this build over HTTP.';console.error(e);}}
init();