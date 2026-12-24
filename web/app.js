const $=id=>document.getElementById(id)
function show(title,body){$('heading').textContent=title;$('body').textContent=body;$('panel').showModal()}
$('close').onclick=()=>$('panel').close()
$('help').onclick=async()=>show('FloodSense · Help',await (await fetch('HOW_TO_USE.md')).text())
async function start(){
 const d=await (await fetch('event')).json()
 if(!d){$('title').textContent='No completed inspection';$('summary').textContent='Run the Germany pilot with the verified RGB TIFF pair, mapping CSV, reference CSV and GeoJSON. Then reopen FloodSense. See Help for steps.';$('source').disabled=$('exports').disabled=true;return}
 const imgs=await Promise.all(['before','after'].map(async n=>{let img=new Image();img.src=n+'.png';await img.decode();return img}))
 let reviews=await (await fetch('reviews')).json()
 const all=d.features,roads=all.filter(r=>r.kind==='road'),meters=n=>n.toFixed(1)+' m'
 $('title').textContent='Germany  /  Tile '+d.tile
 $('summary').textContent=roads.length+' roads · '+(all.length-roads.length)+' buildings · '+meters(d.road_m.flooded)+' labeled flooded · '+meters(d.road_m.unknown)+' unknown · Acquisition dates unavailable'
 $('source').onclick=()=>show('Source pair',d.assets.slice(3).map((a,i)=>(i?'AFTER':'BEFORE')+'    '+a.asset_id+'\n'+a.shape.join(' × ')+' px · '+a.crs+' · RGB\nAcquisition time unavailable\nSHA-256   '+a.sha256).join('\n\n')+'\n\nSpaceNet 8 · Germany Training Public · CC BY-SA 4.0\n'+d.assets[2].asset_id+' · '+all.length+' vector features\n'+d.valid_pixels+' / '+d.pixels+' valid grid pixels. Grid overlap does not guarantee visibility. Dates and landmark alignment need review.')
 $('exports').onclick=()=>show('Evidence exports','Saved during processing in\nruns/'+d.run+'/\n\nexposure.gpkg   ·   '+all.length+' features in EPSG:32632\nRoad length   '+meters(d.total_m)+'\nFlooded   '+meters(d.road_m.flooded)+'     Unknown   '+meters(d.road_m.unknown)+'\n\nevent_manifest.json   ·   Source hashes, grid and labels\noverlay.png   ·   Annotated post-event image\n\nInspection ranking unavailable. A reviewed network and dated facility entrances are missing. Notes stay in the local review database.')
 ;['pre','post'].forEach((id,i)=>$(id).textContent='Date unavailable · '+d.assets[i+3].asset_id.split('_')[0]+'  ·  '+d.assets[i+3].shape[0]+' px')
 $('content').hidden=false
 let chosen=roads.find(r=>r.bridge==='yes')||roads[0],z=1,x=650,y=650
 const drafts=new Map()
 function toggle(id,cls){$(id).onclick=()=>{const on=document.body.classList.toggle(cls);$(id).setAttribute('aria-pressed',String(on));$('slider').hidden=!document.body.classList.contains('wipe');$('before').previousElementSibling.firstChild.textContent=document.body.classList.contains('wipe')?'Before / After':'Before flood';draw()}}
 toggle('compare','wipe');toggle('full','wide')
 function updateSplit(){
  const percent=Number($('split').value)
  $('percent').textContent=percent+'%'
  $('split').setAttribute('aria-valuetext',percent+'% before, '+(100-percent)+'% after')
 }
 $('split').oninput=()=>{updateSplit();draw()}
 updateSplit()
 $('next').onclick=()=>{
  const unresolved=roads.filter(r=>r.review)
  $('filter').value='road'
  select(unresolved[(unresolved.indexOf(chosen)+1)%unresolved.length])
 }
 function draw(){
   const w=1300/z
   x=Math.min(1300-w/2,Math.max(w/2,x));y=Math.min(1300-w/2,Math.max(w/2,y))
   $('zoom').textContent=z+'×  ·  Linked views'
   ;['before','after'].forEach((id,i)=>{
    const c=$(id).getContext('2d')
    c.setTransform(z,0,0,z,650-x*z,650-y*z);c.drawImage(imgs[i],0,0)
    if(!i&&document.body.classList.contains('wipe')){
     const l=13*Number($('split').value)
     c.save();c.setTransform(1,0,0,1,0,0);c.beginPath();c.rect(l,0,1300-l,1300);c.clip()
     c.setTransform(z,0,0,z,650-x*z,650-y*z);c.drawImage(imgs[1],0,0);c.restore()
     if(l>0 && l<1300){c.save();c.resetTransform();c.fillStyle='#fff';c.fillRect(l-3,0,6,1300);c.restore()}
    }
    if(!$('labels').checked)return
    for(const r of [...all,chosen]){
      c.setLineDash(r.status==='unknown'?[16/z,9/z]:[])
      c.beginPath();r.xy.forEach(([a,b],j)=>j?c.lineTo(a,b):c.moveTo(a,b))
      c.strokeStyle='#071A33';c.lineWidth=(r.kind==='road'?8:5)/z;c.stroke();c.strokeStyle=r.status==='flooded'?'#66AEFF':'#FF973D'
      if(r===chosen){c.strokeStyle='#071A33';c.lineWidth=13/z;c.stroke();c.strokeStyle='white'}
      c.lineWidth=(r===chosen?7:r.kind==='road'?5:2.5)/z;c.stroke()
    }
   })
 }
 function details(){
  const r=chosen
  $('details').textContent=r.id+' · '+r.status+' · '+(r.length_m?meters(r.length_m):r.area_m2.toFixed(1)+' m²')+(r.bridge==='yes'?' · Bridge. Water below may leave the deck clear. Check the crossing. Closure unconfirmed.':r.kind==='road'?(r.status==='unknown'?' · No flood label. Check visibility.':' · Flood label may indicate water or debris. Check access.')+' Closure unconfirmed.':' · Interior damage unknown.')
  const notes=reviews.filter(a=>a.id===r.id)
  $('undo').hidden=!notes.length||notes[0].note==='[withdrawn]'
  $('history').textContent=notes.map(a=>a.time+' UTC · '+a.note).join('\n')
 }
 function select(r){
  drafts.set(chosen.id,$('note').value);chosen=r;$('note').value=drafts.get(r.id)||'';$('notice').textContent=''
  const mid=t=>(Math.min(...t)+Math.max(...t))/2
  x=mid(r.xy.map(p=>p[0]));y=mid(r.xy.map(p=>p[1]));z=2;list();draw();$('list').querySelector('.active')?.focus({preventScroll:true});const b=$('list').querySelector('.active');if(b)$('list').scrollTop=b.offsetTop-$('list').firstChild.offsetTop
 }
 function list(){
  const f=$('filter').value
  const items=all.filter(r=>r.kind===f||r.status===f||(f==='bridge'&&r.bridge==='yes')).sort((a,b)=>Number(!!b.bridge)-Number(!!a.bridge))
  $('list').replaceChildren(...items.map(r=>{const b=document.createElement('button');b.textContent=(r.bridge?'Bridge ':r.id+'  ')+r.status;b.className=r===chosen?'active':'';b.onclick=()=>select(r);return b}))
  details()
 }
 $('filter').onchange=()=>{list();$('list').firstChild?.click()}
 $('save').onclick=()=>saveNote($('note').value.trim())
 $('undo').onclick=()=>saveNote('[withdrawn]')
 async function saveNote(note){
   const id=chosen.id
   if(!note){$('notice').textContent='Enter a note first.';return}
   let res;try{res=await fetch('reviews',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({note,id,v:reviews.find(a=>a.id===id)?.v||0})})}catch{$('notice').textContent='Cannot save. Keep your draft and retry.';return}
   if(!res.ok){$('notice').textContent='Conflict. Copy your note and reload.';return}
   reviews=await res.json();if(chosen.id!==id)return;if(note!=='[withdrawn]')$('note').value='';$('notice').textContent='Saved locally';details()
 }
 $('plus').onclick=()=>{z=Math.min(8,z*2);draw()}
 $('minus').onclick=()=>{z=Math.max(1,z/2);draw()}
 $('reset').onclick=()=>{z=1;draw()}
 $('labels').onchange=draw
 for(const id of ['before','after'])$(id).onclick=e=>{
  let rect=e.target.getBoundingClientRect()
  x+=((e.clientX-rect.left)/rect.width-.5)*1300/z;y+=((e.clientY-rect.top)/rect.height-.5)*1300/z;z=Math.min(8,z*2);draw()
 }
 list();draw();document.body.dataset.ready='yes'
}
start().catch(()=>{$('title').textContent='Evidence unavailable. Check the run and restart.'})







