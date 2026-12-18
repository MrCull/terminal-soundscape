// Small, original cut-paper port landscapes for the three scene mixes.
export function landscape(type,id){
 const crane=type==='crane', ship=type==='ship'
 const [top,sky,sun,mist,mid,ink]=crane?['#ae4d50','#ffb354','#ffe093','#c56143','#733341','#271f2d']:ship?['#175779','#7adacd','#f6f8b7','#398b98','#215870','#102c40']:['#322e7b','#df8bbb','#ffd6c2','#836298','#48386f','#1c1c39']
 let body=''
 const many=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('')
 const rect=(x,y,w,h,c=ink)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}"/>`
 const path=(d,c=ink)=>`<path d="${d}" fill="${c}"/>`
 const line=(d,w=1,c=ink)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}"/>`
 function gantry(x,y,s,c){
  return `<g transform="translate(${x} ${y}) scale(${s})">`+
    line('M-23 118L-4 38V0H6V38L34 118M-22 83H28M-12 64H16',5,c)+
    line('M-108 38L-3 0L62 38M-59 38L-3 0M-17 85L17 64M-15 64L19 84',1.8,c)+
    rect(-114,35,188,6,c)+rect(21,25,44,10,c)+rect(41,41,16,9,c)+rect(-14,72,17,13,c)+
    line('M-75 40V74M-56 40V74M-73 74L-56 41M-57 74L-75 41',1,c)+
    rect(-86,73,42,16,c)+rect(-80,40,28,6,c)+rect(-28,114,14,7,c)+rect(29,114,14,7,c)+
    rect(23,28,16,2,sun)+'</g>'
 }
 function box(x,y,c){
  return rect(x,y,47,18,c)+rect(x,y,47,1,sky)+many(11,i=>rect(x+2+i*4,y+2,1,15,ink))
 }
 body+=`<circle cx="${crane?240:ship?195:342}" cy="${ship?75:62}" r="${ship?34:crane?43:25}" fill="${sun}"/>`
 body+='<g opacity=".24">'+many(19,i=>rect(i*179%447-20,16+i*31%81,27+i*17%81,i%3+1,sky))+'</g>'
 body+=path('M0 92L42 77L68 89L136 72L190 95L275 80L320 89L384 68L440 86V170H0Z',mist)
 body+=many(44,i=>rect(i*10,93+i*23%19,11,60,mid))
 body+=many(5,i=>gantry(i*108+30,54+i*31%30,.49,mid))
 body+=rect(0,118,440,60,ship?'#297889':mid)
 if(crane){
   body+=gantry(147,29,.89,ink)+gantry(342,10,1.14,ink)
   body+=many(10,i=>box(i*48,137,mid))+many(3,i=>box(8+i*48,118,ink))
 }else if(ship){
   body+=many(70,i=>rect(i*53%440,119+i*13%52,3+i*19%37,1,i%2?mist:sky))
   body+=path('M104 99H406L379 130H137Z')+rect(125,108,266,3,mid)
   body+=rect(158,63,37,37)+rect(149,69,54,7)+rect(151,71,47,2,sun)+rect(174,40,3,28)+rect(164,48,23,2)+rect(138,76,12,25)
   body+=many(4,i=>box(201+i*48,81,i%2?mid:'#ae6144'))+many(3,i=>box(203+i*48,62,i%2?'#aa5442':mid))+box(251,43,mid)
   body+=line('M370 81V53L382 80M212 62V40',2)
 }else{
   body+=many(4,i=>gantry(60+i*120,29+i*5,.68,mid))
   body+=many(10,i=>box(i*48,99,mid))+many(3,i=>box(0+i*48,80,ink))+many(3,i=>box(340+i*48,80,ink))
   body+=rect(0,132,440,50)+line('M170 111V35M165 35H184M381 109V15M371 15H391',3)+rect(164,35,20,4,sun)+rect(372,15,19,4,sun)
   body+=rect(162,73,130,41)+rect(162,74,130,2,sky)+many(29,i=>rect(167+i*4,78,1,33,mid))
   body+=path('M151 116H298V70H335L354 98V123H151Z')+path('M312 78H331L344 97H312Z',sky)+rect(345,108,10,5,sun)
   body+=many(5,i=>`<circle cx="${[181,206,278,303,338][i]}" cy="123" r="12" fill="${ink}" stroke="${mid}" stroke-width="3"/>`)
 }
 return `<svg aria-hidden="true" viewBox="0 0 440 170" preserveAspectRatio="xMidYMid slice"><defs><linearGradient id="${id}" x2="0" y2="1"><stop stop-color="${top}"/><stop offset=".64" stop-color="${sky}"/></linearGradient></defs>${rect(0,0,440,170,'url(#'+id+')')}${body}</svg>`
}
