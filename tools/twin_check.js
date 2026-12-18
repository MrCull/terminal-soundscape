async () => {
  const {PositionalSound} = await import('./positionalSound.js')
  const {SOUND_PROFILES} = await import('./soundMixer.js')
  const {profiles} = await (await fetch('./assets/manifest.json')).json()
  const check = (ok, msg) => { if (!ok) throw Error(msg) }
  check(Object.keys(SOUND_PROFILES).length === Object.keys(profiles).length, 'Mixer changed')
  const ctx = new AudioContext()
  const starts = []
  const makeSource = ctx.createBufferSource.bind(ctx)
  ctx.createBufferSource = () => {
    const node = makeSource()
    const start = node.start.bind(node)
    node.start = (at, offset=0) => {
      start(at, offset)
      starts.push({offset, loop:node.loop})
    }
    return node
  }
  let level = .15
  const engine = new PositionalSound(()=>level, {createContext:()=>ctx})
  const camera = {x:0,y:0,z:0}
  const sources = Object.entries(profiles).map(([id,p])=>{
    const actual = SOUND_PROFILES[id]
    check(actual.loop === p.loop && (actual.positional !== false) === p.positional, id)
    check(JSON.stringify(actual.when) === JSON.stringify(Object.fromEntries(
      p.machines.map(machine=>[machine,p.states]))), id+' triggers')
    return {...camera,id,machine:p.machines[0],motion:p.states[0]}
  })
  engine.update(camera,sources)
  for(let i=0;i<100 && engine.buffers.size<sources.length;i++)
    await new Promise(resolve=>setTimeout(resolve,50))
  check(engine.buffers.size===sources.length,'Some WAVs did not load')
  engine.update(camera,sources)
  check(starts.length===sources.length,'Missing voices')
  const shots = starts.filter(x=>!x.loop)
  check(shots.length===3 && shots.every(x=>x.offset===0),'Skipped one-shot attacks '+JSON.stringify(shots))
  check(starts.some(x=>x.loop && x.offset>0),'Loops all in sync')
  engine.update(camera,sources)
  check(starts.length===sources.length,'Duplicate starts')
  engine.update(camera,[])
  check(!engine.running.size,'Stuck voices')
  engine.update(camera,Array.from({length:30},(_,i)=>({...camera,id:String(i),machine:'truck',motion:'driving'})))
  check(engine.running.size===12,'Voice cap')
  level=0
  engine.update(camera,sources)
  check(!engine.running.size,'Mute failed')
  engine.dispose()
}
