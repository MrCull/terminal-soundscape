import {landscape} from './art.js'
const $=s=>document.querySelector(s)
const icons={
 play:'M6 4L20 12L6 20Z', pause:'M6 4h4v16H6zM14 4h4v16h-4z',
 next:'M4 5l11 7-11 7zM18 5h2v14h-2z',prev:'M20 5L9 12l11 7zM4 5h2v14H4z',
 heart:'M12 21L3 12C-3 5 7 0 12 7C17 0 27 5 21 12Z',
 filter:'M3 7h4m4 0h10M3 17h10m4 0h4M7 5h4v4H7zM13 15h4v4h-4z',
 loop:'M3 11V8q0-3 3-3h14l-3-3m3 3-3 3M21 13v3q0 3-3 3H4l3-3m-3 3 3 3',
 one:'M3 12h4l2-8 4 16 2-8h6',search:'M16 16l5 5M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0',
 info:'M12 11v6M12 7v.5M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0',
 close:'M5 5l14 14M5 19L19 5',volume:'M3 9h4l5-4v14l-5-4H3zM16 8q4 4 0 8M19 5q7 7 0 14',
 mute:'M3 9h4l5-4v14l-5-4H3zM16 9l5 6m0-6-5 6'
}
function icon(k,size=19){
 return `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="${['play','pause','next','prev'].includes(k)?'currentColor':'none'}" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="${icons[k]}"/></svg>`
}
document.querySelectorAll('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon))
const {pack,tracks,scenes,categories,equipment,moves}=await fetch('library.json').then(r=>r.json()).catch(e=>{
 $('#summary').textContent='Library unavailable. Refresh to try again.'
 throw e
})
const mixes=scenes.map(([id,art,layers])=>({id,art,layers,group:'Scene mix',seconds:16}))
const byId=new Map(tracks.map(t=>[t.id,t]))
const name=t=>t.id.replaceAll('-',' ')
const format=n=>Math.floor(n/60)+':'+String(Math.floor(n%60)).padStart(2,'0')
const duration=t=>t.seconds.toFixed(t.seconds<2?2:1)+' s'
const art=t=>t.art||(['Vessels','Port & rail'].includes(t.category)?'ship':t.category==='Vehicles'?'yard':'crane')
const pressed=(el,on)=>el.setAttribute('aria-pressed',String(on))
const toggleIcon=on=>icon(on?'pause':'play',17)
const msg=s=>$('#notice').textContent=s
let notes={}
try{notes=JSON.parse(localStorage.astraNotes||'{}')}catch{}
function update(t,props){
 notes[t.id]={...notes[t.id],...props}
 try{localStorage.astraNotes=JSON.stringify(notes)}catch{msg('Storage unavailable. Notes will only last for this visit.')}
}
let results=[],category='All sounds',saved=false,current=tracks[0],running=false,repeat=false
let context, master, source, start=0, offset=0, version=0
const fleet=$('#equipment'), machine=$('#machine')
const twin=document.createElement('optgroup'), extra=document.createElement('optgroup')
twin.label='Terminal Twin'
extra.label='Other equipment & environments'
fleet.append(twin,extra)
for(const [key,label] of Object.entries(equipment)){
 const count=tracks.filter(t=>t.equipment.includes(key)).length
 const group=moves[key]?twin:extra
 group.append(new Option(label+' ('+count+')',key))
 if(moves[key])machine.add(new Option(label,key))
}
let stage=-1, envelope, pausedPart=-1, finishTimer
function setStage(index){
 stage=index
 $('#finish').disabled=index!==1
 $('#phase').textContent=['Starting…','Looping until you finish','Ending…'][index]||'Start a move or play any part below.'
 for(const [i,b] of [...$('#parts').children].entries())b.classList.toggle('active',i===index)
}
function playPart(i){
 launch(byId.get(moves[machine.value].parts[i]),0,i)
}
function chooseMove(){
 pausedPart=-1
 if(stage>=0){stop();offset=0;paint()}
 const move=moves[machine.value]
 $('#parts').replaceChildren(...move.parts.map((id,i)=>{
  const b=document.createElement('button')
  b.textContent=(i===1?'↻ ':'▶ ')+name(byId.get(id))
  b.title=move.triggers[i]
  b.onclick=()=>i===0?launch(byId.get(id)):playPart(i)
  return b
 }))
 setStage(-1)
}
$('#moves').onclick=()=>{
 const panel=$('#cycle')
 panel.hidden=!panel.hidden
 $('#moves').setAttribute('aria-expanded',!panel.hidden)
 $('#moves').textContent=panel.hidden?'▶ Try a movement':'Close movement'
 if(panel.hidden&&stage>=0){stop();offset=0;paint()}
}
machine.onchange=chooseMove
fleet.onchange=()=>{
 if(moves[fleet.value]){machine.value=fleet.value;chooseMove()}
 render()
}
$('#begin').onclick=()=>playPart(0)
$('#finish').onclick=()=>playPart(2)
chooseMove()

const cache=new Map()
async function decode(t){
 if(!cache.has(t.id)){
  cache.set(t.id,fetch(t.file+'?v='+t.sha256.slice(0,12)).then(r=>{
   if(!r.ok)throw Error(r.status)
   return r.arrayBuffer()
  }).then(b=>context.decodeAudioData(b)).catch(e=>{cache.delete(t.id);throw e}))
  if(cache.size>20)cache.delete(cache.keys().next().value)
 }
 return cache.get(t.id)
}
async function buffer(t){
 if(!t.layers)return decode(t)
 const offline=new OfflineAudioContext(1,32000*t.seconds,32000)
 await Promise.all(t.layers.map(async ([id,at,level])=>{
   const s=offline.createBufferSource(),gain=offline.createGain()
   s.buffer=await decode(byId.get(id))
   s.loop=byId.get(id).loop
   const end=Math.min(t.seconds,at+(['Reversing alarm','Crane start'].includes(byId.get(id).group)?3:t.seconds))
   gain.gain.setValueAtTime(s.loop?0:level,at)
   gain.gain.linearRampToValueAtTime(level,at+(s.loop ? .36 : .01))
   gain.gain.setValueAtTime(level,end-.7)
   gain.gain.linearRampToValueAtTime(0,end)
   s.connect(gain).connect(offline.destination)
   s.start(at)
   s.stop(end)
 }))
 return offline.startRendering()
}
function position(){
 if(!source)return offset
 const seconds=Math.max(0,context.currentTime-start)
 return repeat?seconds%current.seconds:Math.min(seconds,current.seconds)
}
function stop(){
 clearTimeout(finishTimer)
 version++
 setStage(-1)
 if(source){
  source.onended=null
  const now=context.currentTime
  envelope.gain.cancelScheduledValues(now)
  envelope.gain.setValueAtTime(envelope.gain.value,now)
  envelope.gain.linearRampToValueAtTime(0,now+.07)
  source.stop(now+.08)
  source=null
 }
 running=false
}
async function launch(t,at=0,part=-1){
 stop()
 pausedPart=-1
 setStage(part)
 if(t!==current||part>=0)repeat=!!t.loop

 current=t
 offset=at
 running=true
 const ticket=version
 paint()
 try{
  if(!context){
   context=new AudioContext()
   master=context.createGain()
   master.connect(context.destination)
   adjust()
  }
  await context.resume()
  if(part===0){
   for(const id of moves[machine.value].parts.slice(1))decode(byId.get(id)).catch(()=>{})
  }
  const data=await buffer(t)
  if(ticket!==version)return
  source=context.createBufferSource()
  source.buffer=data
  source.loop=repeat
  envelope=context.createGain()
  source.connect(envelope).connect(master)
  if(t.loop){
   envelope.gain.setValueAtTime(0,context.currentTime)
   envelope.gain.linearRampToValueAtTime(1,context.currentTime+.09)
  }
  source.onended=()=>{
   if(version!==ticket)return
   source=null
   if(part===0){playPart(1);return}
   stop();offset=0;paint()
  }
  start=context.currentTime-at
  source.start(0,at)
  if(part===1&&+$('#travel').value){
   const seconds=+$('#travel').value
   $('#phase').textContent='Travelling for '+seconds+' s'
   finishTimer=setTimeout(()=>{if(ticket===version)playPart(2)},seconds*1000)
  }
 }catch(e){
  if(ticket!==version)return
  stop()
  paint()
  $('#sub').textContent='Playback unavailable. Try again.'
  console.error(e)
 }
}
function toggle(t){
 if(t===current&&running){
  pausedPart=stage
  offset=position()
  stop()
  paint()
 }else launch(t,t===current?offset:0,t===current?pausedPart:-1)
}
function paint(){
 $('#repeat').disabled=stage>=0
 $('#title').textContent=name(current)
 $('#sub').textContent=current.layers?'Scene mix · Show sounds':current.group+' · '+current.kind
 $('#cover').innerHTML=landscape(art(current),'coverArt')
 $('#play').innerHTML=toggleIcon(running)
 $('#play').ariaLabel=running?'Pause':'Play'
 $('#duration').textContent=format(Math.ceil(current.seconds))
 pressed($('#repeat'),repeat)
 document.querySelectorAll('.row[data-id],.scene').forEach(el=>{
   const active=el.dataset.id===current.id&&running
   el.classList.toggle('active',active)
   el.querySelector('.circle').innerHTML=toggleIcon(active)
   const button=el.matches('.scene')?el:el.querySelector('.circle')
   button.ariaLabel=(active?'Pause ':'Play ')+el.dataset.id
   const path=el.querySelector('.wave svg+svg')
   if(path)path.style.clipPath='inset(0 100% 0 0)'
 })
 progress()
}
function fill(slider){
 slider.style.background='linear-gradient(to right,var(--accent) '+slider.value*100+'%,#464b56 0)'
}
function progress(){
 const now=position(),p=now/current.seconds
 $('#elapsed').textContent=format(now)
 $('#seek').value=p
 fill($('#seek'))
 const wave=$('.row[data-id="'+current.id+'"] .wave svg+svg')
 if(wave)wave.style.clipPath='inset(0 '+(100-p*100)+'% 0 0)'
}
setInterval(()=>{if(running)progress()},65)
function adjust(){
 const amount=Number($('#volume').value)
 if(master)master.gain.setTargetAtTime(amount,context.currentTime,.01)
 $('#mute').innerHTML=icon(amount?'volume':'mute')
 fill($('#volume'))
}
let lastVolume=.36
$('#volume').oninput=adjust
$('#mute').onclick=()=>{
 const v=$('#volume')
 if(+v.value){lastVolume=v.value;v.value=0}else v.value=lastVolume
 adjust()
}
$('#play').onclick=()=>toggle(current)
$('#repeat').onclick=()=>{
 const previousRepeat=repeat
 const at=position()
 repeat=!previousRepeat
 if(running)launch(current,at)
 else paint()
}
$('#seek').oninput=e=>{
 const at=Math.min(.9999,e.target.value)*current.seconds
 if(running)launch(current,at,stage)
 else{offset=at;progress()}
}
function skip(step){
 const list=current.layers?mixes:results
 if(!list.length)return
 const i=list.indexOf(current)
 launch(list[i<0?0:(i+step+list.length)%list.length])
}
$('#prev').onclick=()=>skip(-1)
$('#next').onclick=()=>skip(1)
function details(t){
 const box=$('#detail')
 box.replaceChildren()
 function add(tag,txt,parent=box){
  const el=document.createElement(tag)
  el.textContent=txt
  parent.append(el)
  return el
 }
 add('h2',name(t))
 if(t.layers){
  add('p','Listen to a layer or adjust levels and play the mix again. Changes last for this visit.')
  for(const part of t.layers){
    const [id,at,level]=part
    const layer=byId.get(id)
    const row=add('div','')
    row.className='layer'
    add('button',format(at)+' · '+name(layer),row).onclick=()=>launch(layer)
    const slider=add('input','',row)
    const value=add('output',Math.round(level*100)+'%',row)
    Object.assign(slider,{type:'range',min:'0',max:'100',value:String(Math.round(level*100))})
    slider.setAttribute('aria-label',name(layer)+' level')
    slider.oninput=()=>{
     part[2]=+slider.value/100
     value.textContent=slider.value+'%'
    }
  }
  add('button','Play adjusted mix').onclick=()=>launch(t)
 }else{
  if(t.review==='review-for-replacement')add('p','Review for possible replacement · 3/5 sim use')
  add('p',t.description)
  if(t.twin)add('p',t.twin+' · '+pack.profiles[t.twin].states.join(' / '))
  add('p',t.equipment.map(k=>equipment[k]).join(' · '))
  add('p','Events · '+t.events.join(' / '))
  for(const [key,label] of [['realism','Realism'],['usefulness','Sim use']]){
   const n=t.ratings[key]
   add('p',label+'  '+'★'.repeat(n)+'☆'.repeat(5-n)+'  '+n+'/5')
  }
  add('small','Astra estimates for this role. Tags describe possible uses. Check credits for the recorded source.')
  add('p',[t.group,t.kind,t.loop?'Loop':'One-shot',duration(t),t.lufs+' LUFS',t.true_peak_dbtp+' dBTP'].join(' · '))
  add('button','Play from start').onclick=()=>launch(t)
  add('button','Similar sounds').onclick=()=>{
   reset()
   $('#search input').value=t.group
   render()
   $('dialog').close()
  }
  if(t.loop)add('button','Hear loop join').onclick=()=>{
   repeat=true
   launch(t,Math.max(t.seconds*.5,t.seconds-.8))
  }
  const review=add('fieldset','')
  add('legend','My review · saved locally',review)
  for(const [key,title,values] of [
   ['verdict','Verdict',['Unrated','Keep','Replace','Reject']],
   ['overall','Overall vote',['—','1','2','3','4','5']]
  ]){
   const field=add('label',title,review)
   const select=add('select','',field)
   select.id='my-'+key
   for(const value of values)select.add(new Option(value,value))
   select.value=rating(t)[key]||values[0]
   select.onchange=()=>{
    update(t,{opinion:{...rating(t),sha256:t.sha256,[key]:select.value}})
    render()
   }
  }
  const label=add('label','Listening notes · saved on this device')
  label.style.display='block'
  label.style.marginTop='18px'
  const text=add('textarea','',label)
  text.rows=3
  text.value=note(t)
  text.oninput=()=>update(t,{text:text.value,textHash:t.sha256})
  const s=t.source
  const credit=add('details','')
  add('summary','Source & edit credits',credit)
  if(typeof s==='string')add('p',s,credit)
  else{
   add('p',s.attribution,credit)
   add('p','Astra edit from '+s.start+' s. '+s.changes,credit)
   add('a','Source recording',credit).href=s.source_url
   add('span',' · ',credit)
   add('a',s.license,credit).href=s.license_url
  }
  add('p','Audition copy · Human review pending.',credit)
 }
 $('dialog').showModal()
}
$('.now').onclick=()=>details(current)
$('.now').setAttribute('role','button')
$('.now').tabIndex=0
$('.now').onkeydown=e=>{if(e.key==='Enter')details(current)}
$('.now').style.cursor='pointer'
function showScenes(){
 $('#scenes').replaceChildren()
 const first=$('#collection').selectedIndex*3
 for(const t of mixes.slice(first,first+3)){
  const scene=document.createElement('button')
  scene.className='scene'
  scene.dataset.id=t.id
  scene.innerHTML=landscape(t.art,t.art)+'<strong>'+name(t)+'</strong><small>Scene mix · 16 s</small><span class="circle"></span>'
  scene.onclick=()=>toggle(t)
  $('#scenes').append(scene)
 }
 paint()
}
$('#collection').onchange=showScenes
showScenes()
function starCell(cell,t){
 cell.innerHTML='<b>My vote</b>'
 const stars=document.createElement('div')
 stars.className='stars'
 stars.setAttribute('role','group')
 stars.setAttribute('aria-label','My overall vote for '+name(t))
 cell.append(stars)
 function show(){
  const score=Number(rating(t).overall)||0
  for(const [i,button] of [...stars.children].entries()){
   const selected=score===i+1
   pressed(button,selected)
   button.classList.toggle('filled',i<score)
   button.title=selected?'Clear my rating':'Overall · '+(i+1)+' of 5'
  }
 }
 for(let n=1;n<=5;n++){
  const button=document.createElement('button')
  button.textContent='★'
  button.setAttribute('aria-label',n+' of 5')
  button.onclick=()=>{
   const value=rating(t).overall===String(n)?'—':String(n)
   update(t,{opinion:{...rating(t),sha256:t.sha256,overall:value}})
   if(voteModes[voteFilter](t)){
    show()
    updateTally()
   }else render()
  }
  stars.append(button)
 }
 show()
}
function row(t){
 const el=document.createElement('div')
 el.className='row'
 el.dataset.id=t.id
 const keys=fleet.value?[fleet.value,...t.equipment.filter(k=>k!==fleet.value)]:t.equipment
 const opinion=rating(t).verdict
 const tags=keys.slice(0,3).join(' / ').toUpperCase()+(keys.length>3?' +'+(keys.length-3):'')
 const bars=t.wave.map((v,i)=>'M'+(i*3+1)+' '+(50-v/2)+'v'+Math.max(3,v)).join('')
 const wave='<svg aria-hidden="true" viewBox="0 0 432 100" preserveAspectRatio="none"><path d="'+bars+'" stroke="currentColor" stroke-width="2"/></svg>'
 el.innerHTML=`<button class="circle"></button><div class="score"></div><button class="name">${name(t)}<small>${t.group} · ${tags}${opinion&&opinion!=='Unrated'?' · '+opinion:''}</small>
 ${t.review==='review-for-replacement'?'<small class="rating">Review for replacement</small>':''}</button>
 <button class="wave" aria-label="Play from position in ${name(t)}">${wave+wave}</button>
 <div class="score estimates"><b>Astra</b>Realism ${t.ratings.realism}/5<br>Sim use ${t.ratings.usefulness}/5</div>
 <span>${duration(t)}</span><span class="kind ${t.kind}">${t.kind}</span>
 <span class="mode">${icon(t.loop?'loop':'one',16)}${t.loop?'Loop':'One-shot'}</span>
 <button class="fav" aria-label="Favourite ${name(t)}">${icon('heart')}</button>
 <button class="info" aria-label="Details for ${name(t)}">${icon('info')}</button>`
 starCell(el.querySelector('.score'),t)
 el.querySelector('.circle').onclick=()=>toggle(t)
 el.querySelector('.wave').onclick=e=>{
  const rect=e.currentTarget.getBoundingClientRect()
  launch(t,e.detail?Math.min(.999,Math.max(0,(e.clientX-rect.left)/rect.width))*t.seconds:0)
 }
 el.querySelector('.name').onclick=el.querySelector('.info').onclick=()=>details(t)
 const fav=el.querySelector('.fav')
 pressed(fav,!!notes[t.id]?.saved)
 fav.onclick=()=>{
  update(t,{saved:!notes[t.id]?.saved})
  render()
 }
 return el
}
for(const c of ['All sounds',...categories]){
 const button=document.createElement('button')
 button.textContent=c
 button.onclick=()=>{category=c;render()}
 $('nav').append(button)
}
let voteFilter='library',matching=[]
const voted=t=>Number(rating(t).overall)>0
const lowVote=t=>[1,2].includes(Number(rating(t).overall))
const voteModes={library:t=>!lowVote(t),voted,pending:t=>!voted(t),low:lowVote}
const voteButtons=document.querySelectorAll('#votes button')
for(const button of voteButtons)button.onclick=()=>{
 voteFilter=button.value
 render()
}
function updateTally(){
 const counts=tracks.filter(voted).length
 for(const button of voteButtons){
  pressed(button,button.value===voteFilter)
  button.querySelector('b').textContent=matching.filter(voteModes[button.value]).length
 }
 const flagged=tracks.filter(t=>['Replace','Reject'].includes(rating(t).verdict)).length
 $('#tally').textContent=counts+' / '+tracks.length+' voted · '+flagged+' flagged'
}
function render(){
 const verdict=$('#verdict')
 $('#compare').hidden=!role.value
 const words=$('#search input').value.toLowerCase().trim().split(/\s+/)
 const kind=$('#origin').value,mode=$('#mode').value,review=$('#review').value
 matching=tracks.filter(t=>{
  if((category!=='All sounds'&&t.category!==category)||(saved&&!notes[t.id]?.saved))return false
  if(verdict.value&&verdict.value!==(rating(t).verdict||'Unrated'))return false
  if(kind&&kind!==t.kind)return false
  if(mode==='Loop'&&!t.loop||mode==='One-shot'&&t.loop)return false
  if(mode.startsWith('Short')&&(!t.loop||t.seconds>4))return false
  if(review&&(review==='review')!==(t.review==='review-for-replacement'))return false
  if(fleet.value&&!t.equipment.includes(fleet.value))return false
  if(role.value&&role.value!==t.twin)return false
  const wordsInTrack=[t.twin,...(pack.profiles[t.twin]?.states||[]),...t.events,t.review==='review-for-replacement'?'review':'',t.loop&&t.seconds<=4?'short loop':'',...t.equipment,...t.equipment.map(k=>equipment[k]),t.id,name(t),t.group,t.description,t.kind,t.category,t.source.attribution,note(t)].join(' ').toLowerCase()
  return words.every(w=>wordsInTrack.includes(w))
 })
 updateTally()
 results=matching.filter(voteModes[voteFilter])
 const order=$('#sort').value
 if(order==='Realism'||order==='Sim use'){
  const key=order==='Realism'?'realism':'usefulness'
  results.sort((a,b)=>b.ratings[key]-a.ratings[key])
 }
 if(order==='Name')results.sort((a,b)=>a.id.localeCompare(b.id))
 if(order==='Shortest'||order==='Longest')results.sort((a,b)=>(a.seconds-b.seconds)*(order==='Shortest'?1:-1))
 for(const button of $('nav').children)pressed(button,category===button.textContent)
 $('#saved b').textContent=tracks.filter(t=>notes[t.id]?.saved).length
 pressed($('#saved'),saved)
 $('#filters').classList.toggle('active',!!(verdict.value||kind||mode||review||order!=='Featured'))
 $('#results').replaceChildren(...results.map(row))
 $('#count').textContent='Sound ('+results.length+')'
 msg(results.length?'':saved?'No matching favourites. Use the heart beside a sound to save it.':'No matches. Try a different search or reset your filters.')
 if(!results.length){
  const b=document.createElement('button')
  b.textContent="Back to library"
  b.onclick=reset
  $('#notice').append(' ',b)
 }
 paint()
}
function reset(){
 voteFilter='library'
 role.value=''
 saved=false
 category='All sounds'
 $('#search input').value=''
 for(const el of document.querySelectorAll('#options select,#equipment'))el.selectedIndex=0
 render()
}
$('#reset').onclick=reset
$('#saved').onclick=()=>{saved=!saved;render()}
$('#filters').onclick=()=>{
 $('#options').hidden=!$('#options').hidden
 $('#filters').setAttribute('aria-expanded',!$('#options').hidden)
}
for(const el of document.querySelectorAll('#options select,#search input'))el.oninput=render
document.addEventListener('keydown',e=>{
 if($('dialog').open||e.target.matches('input,textarea,select,button')||e.metaKey||e.ctrlKey)return
 if(e.key==='/'){e.preventDefault();$('#search input').focus()}
 if(e.code==='Space'){e.preventDefault();toggle(current)}
})
const role=$('#role'),pick=$('#pick')
const roles=Object.entries(pack.profiles)
const label=key=>key.replace(/[A-Z]/g,c=>' '+c.toLowerCase())
for(const [key] of roles)role.add(new Option(label(key),key))
function preference(key){
 const saved=notes[key]?.pick
 return pack.profiles[key].choices.find(id=>id===saved?.id&&byId.get(id).sha256===saved.sha256)
}
function compare(){
 const key=role.value
 if(key){
  const p=pack.profiles[key]
  $('#cue').textContent=key+' · '+p.machines.join(' / ').toUpperCase()+' · '+p.states.join(' / ')
  $('#guidance').textContent=p.note
  $('#takes').replaceChildren()
  pick.replaceChildren(new Option('Undecided',''))
  for(const [i,id] of p.choices.entries()){
   const t=byId.get(id),button=document.createElement('button')
   button.textContent='▶ '+String.fromCharCode(65+i)+' · '+name(t)+(i?'':' (default)')
   button.onclick=()=>{repeat=t.loop;launch(t)}
   $('#takes').append(button)
   pick.add(new Option(name(t),id))
  }
  pick.value=preference(key)||''
  feedback()
 }
 render()
}
function feedback(){
 const n=roles.filter(([key])=>preference(key)).length
 $('#feedback').textContent=n+' of '+roles.length+' picked on this device · Mix uses defaults for undecided sounds.'
}
pick.onchange=()=>{
 const t=byId.get(pick.value)
 update({id:role.value},{pick:t?{id:t.id,sha256:t.sha256}:null})
 feedback()
}
role.onchange=compare
$('#busy').onclick=()=>{
 const layers=[['harbourAmbience',0,.12],['motorWhine',.3,.25],['truckEngine',1,.25],
  ['gantryAlarm',2,.16],['twistlock',4,.55],['reverseBeeper',6,.24],
  ['airBrake',9,.38],['landingThud',11,.65],['twistlock',12.4,.5]]
 launch({id:'Busy terminal',art:'crane',group:'Scene mix',seconds:16,
  layers:layers.map(([key,time,gain])=>[preference(key)||pack.profiles[key].choices[0],time,gain])})
}
$('#copy').onclick=async()=>{
 const picks={}
 for(const [key,p] of roles){
  const id=preference(key)
  picks[key]={id:id||null,sha256:byId.get(id)?.sha256,
   notes:Object.fromEntries(p.choices.filter(i=>note(byId.get(i))).map(i=>[i,note(byId.get(i))]))}
 }
 try{
  await navigator.clipboard.writeText(JSON.stringify({version:pack.version,picks},null,2))
  $('#feedback').textContent='Copied picks and listening notes for all eight sounds.'
 }catch{$('#feedback').textContent='Clipboard unavailable. Check browser permissions.'}
}
const rating=t=>notes[t.id]?.opinion?.sha256===t.sha256?notes[t.id].opinion:{}
const note=t=>notes[t.id]?.textHash&&notes[t.id].textHash!==t.sha256?'':notes[t.id]?.text||''
for(const [key,p] of roles){
 const button=document.createElement('button')
 const sources=new Set(p.choices.map(id=>byId.get(id).source.sha256).filter(Boolean))
 button.textContent=label(key)+' · '+p.choices.length+' takes · '+sources.size+' recordings'
 button.onclick=()=>{
  reset()
  role.value=key
  compare()
  $('#compare').scrollIntoView({block:'center'})
 }
 $('#coverage').append(button)
}
const transfer=$('#transfer'),report=$('#report'),reviewer=$('#reviewer')
reviewer.value=notes.reviewer?.name||''
reviewer.oninput=()=>update({id:'reviewer'},{name:reviewer.value})
$('#export').onclick=async()=>{
 const reviews={}
 for(const t of tracks){
  const opinion=rating(t)
  if(opinion.sha256||note(t))reviews[t.id]={...opinion,sha256:t.sha256,notes:note(t)}
 }
 transfer.value=JSON.stringify({version:pack.version,reviewer:reviewer.value.trim(),reviews},null,2)
 try{
  await navigator.clipboard.writeText(transfer.value)
  report.textContent='Copied '+Object.keys(reviews).length+' reviews.'
 }catch{
  transfer.select()
  report.textContent='Select and copy the text above.'
 }
}
$('#restore').onclick=()=>{
 try{
  const data=JSON.parse(transfer.value)
  if(data.version!==pack.version||typeof data.reviewer!=='string'||!data.reviews||
     typeof data.reviews!=='object'||Array.isArray(data.reviews))throw Error()
  const changes=[]
  for(const [id,r] of Object.entries(data.reviews)){
   const t=byId.get(id)
   if(!t||t.sha256!==r.sha256||typeof r.notes!=='string'||
     ![undefined,'Unrated','Keep','Reject','Replace'].includes(r.verdict)||
     ![r.overall,r.realism,r.usefulness].every(x=>[undefined,'—','1','2','3','4','5'].includes(x)))throw Error()
   changes.push([t,{opinion:{sha256:t.sha256,verdict:r.verdict,overall:r.overall,realism:r.realism,usefulness:r.usefulness},
                    text:r.notes,textHash:t.sha256}])
  }
  if(!changes.length)throw Error()
  if(!confirm('Import '+changes.length+' reviews? This replaces your votes, verdicts and notes for these clips.'))return
  for(const [t,change] of changes)update(t,change)
  reviewer.value=data.reviewer
  reviewer.oninput()
  render()
  report.textContent='Imported '+changes.length+' reviews.'
 }catch{report.textContent='Unable to import. Check the format, pack version and clip hashes.'}
}

const requested=new URLSearchParams(location.search).get('role')
if(roles.some(([key])=>key===requested))role.value=requested

$('#summary').textContent=tracks.length+' sounds · '+new Set(tracks.map(t=>t.group)).size+' scenarios · Matched at −24 LUFS'
$('#search input').value=new URLSearchParams(location.search).get('q')||''
adjust()
compare()
