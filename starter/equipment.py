"""Equipment fit, suggested triggers and editorial scores for audition drafts."""
labels = {
    'sts':'STS · Ship-to-shore crane', 'asc':'ASC · Automated stacking crane',
    'shc':'SHC · Shuttle carrier', 'truck':'Road truck', 'vessel':'Container vessel',
    'agv':'AGV · Automated guided vehicle', 'rtg':'RTG · Rubber-tyred gantry',
    'rmg':'RMG · Rail-mounted gantry', 'mobile':'Mobile harbour crane',
    'stacker':'Reach stacker', 'straddle':'Straddle carrier', 'forklift':'Forklift',
    'tractor':'Yard tractor', 'rail':'Freight train', 'reefer':'Reefer',
    'gate':'Gate reader', 'yard':'Terminal ambience', 'harbour':'Harbour ambience',
    'container':'Container', 'spreader':'Spreader'
}
handlers = 'sts asc shc rtg rmg mobile stacker straddle'
cranes = 'sts asc rtg rmg mobile'
# Equipment applicability, event tags, realism and usefulness (1–5).
groups = {
    'AGV travel': ('agv','drive',3,4),
    'Cab controls': ('sts mobile stacker shc rtg','control',4,3),
    'Container landing': (handlers+' container truck vessel','putdown contact',3,5),
    'Crane hoist': (cranes+' shc','lift lower',3,5),
    'Crane start': (cranes,'warning start',3,4),
    'Deck machinery': ('vessel','chain',4,3),
    'Engine telegraph': ('vessel','signal',4,3),
    'Forklift hydraulics': ('forklift','lift',3,4),
    'Gate clearance': ('gate truck','entry',3,5),
    'Gate rejection': ('gate truck','denied',3,4),
    'Harbour': ('harbour','ambience',5,4),
    'Mobile harbour crane': ('mobile','operation',5,3),
    'RMG rail crane': ('rmg asc','gantry carry',3,4),
    'RTG yard crane': ('rtg','gantry',3,4),
    'Rail shunting': ('rail','shunt',5,3),
    'Reach stacker': ('stacker','operation',5,3),
    'Reefer': ('reefer container','idle',3,4),
    'Reversing alarm': ('truck shc stacker tractor forklift straddle rtg','reverse warning',4,5),
    'STS gantry crane': ('sts','operation',5,4),
    'Spreader lock': (handlers+' spreader','pickup lock',3,5),
    'Spreader unlock': (handlers+' spreader','putdown unlock',3,5),
    'Steel contact': ('container vessel sts asc','contact',4,4),
    'Straddle carrier': ('straddle shc','drive carry',3,4),
    'Terminal yard': ('yard','ambience',5,4),
    'Trailer coupling': ('truck tractor','couple',3,4),
    'Trolley traverse': ('sts asc rtg rmg','trolley carry',3,5),
    'Truck brake': ('truck tractor','brake stop',3,5),
    'Truck traffic': ('truck yard','drive ambience',5,3),
    'Vessel engine': ('vessel','drive',4,4),
    'Vessel signal': ('vessel','horn',3,4),
    'Waterline': ('vessel harbour','water ambience',5,4),
    'Yard tractor drive': ('tractor','drive',2,3),
    'Yard tractor engine': ('tractor','idle',2,3),
}
overrides = {
    'Rauma-warning':(4,5), 'Dortmund-warning':(4,4), 'Handling-thump':(4,4),
    'Handling-click':(3,4), 'Bridge-drive':(3,4), 'Yard-diesel':(3,4),
    'Queue-release':(3,4), 'Truck-idle':(3,4),
    'Shuttle-glide':(3,4), 'Pump-hold':(3,4), 'Rail-glide':(3,4), 'RTG-roll':(3,3),
    'Back-up':(4,4), 'Pin-seat':(3,4), 'Pin-return':(3,4), 'Fifth-wheel':(3,4),
    'Tug-drive':(3,4), 'Tug-idle':(3,4), 'Harbour-toot':(3,3),
    'Valve-release':(3,4), 'Trolley-glide':(3,4), 'Carrier-roll':(3,4),
    'Landing-heavy':(4,4), 'Landing-square':(4,4), 'Landing-light':(3,4),
    'Box-loaded':(3,4), 'Box-empty':(3,4), 'Box-settle':(3,4),
    'Quay-impact':(4,4), 'Latch-seated':(4,5), 'Latch-open':(4,5),
    'Hoist-take-up':(4,4), 'Hoist-pay-out':(4,4), 'Carrier-pass':(4,3),
    'Quay-klaxon':(3,4), 'Workboat-call':(3,3),
    'Tractor-pull':(3,4), 'Tractor-hum':(3,4), 'Rail-travel':(3,4),
    'Stacker-roll':(4,4), 'Truck-roll':(4,4), 'Cooler-air':(3,4),
    'STS-traverse':(4,4), 'Berth-hum':(3,4),
    'Gull-single':(5,5), 'Gull-answer':(5,4), 'Gull-flock':(5,4),
    'Quay-hiss':(3,4), 'Trolley-run':(4,4),
    'Ice-hall':(3,3), 'Ice-motor':(3,3), 'Niehl-evening':(5,5),
    'Shuttle-approach':(3,3), 'Stacker-tail':(4,4), 'Muggia-channel':(5,5)
}
# Auditioned synth sketches. A recognisable trigger can still sound artificial.
synth_scores = {
    'Reader-error': (3,4), 'Gate-denied': (3,4), 'Reverse-pulse': (3,4), 'Reefer-fan': (3,4),
    'Gate-pass': (3,4), 'Gate-clear': (3,4),
}
actions = {
    'Rauma-warning':'gantrying warning', 'Dortmund-warning':'gantrying warning',
    'Yard-diesel':'idle drive', 'Valve-release':'braking',
    'Gantry-pulse':'gantrying warning', 'Gantry-call':'gantrying warning',
    'Truck-idle':'idle', 'Queue-release':'braking',
    'Gull-single':'ambience gull', 'Gull-answer':'ambience gull', 'Gull-flock':'ambience gull',
    'Stacker-roll':'drive carry', 'STS-traverse':'trolley carry', 'Truck-roll':'drive',
    'Hoist-take-up':'pickup lift', 'Hoist-pay-out':'lower putdown',
    'Stacker-tail':'stop',
    'Breskens-departure':'departure'
}


def annotate(track):
    name = track['id']
    if track['group'].endswith(' movement'):
        machine, event = name.lower().split('-')
        track['equipment'] = [machine]
        track['events'] = [event]
        track['ratings'] = dict(realism=4 if machine in ('sts','truck') else 3,
                                usefulness=5 if track['loop'] else 4)
        return
    machines, events, realism, usefulness = groups[track['group']]
    realism, usefulness = overrides.get(name, (realism, usefulness))
    if isinstance(track['source'], str):
        realism, usefulness = synth_scores[name]
    if name == 'STS-traverse':
        machines += ' asc'
    if name == 'Stacker-roll':
        machines += ' shc'
    track['equipment'] = machines.split()
    track['events'] = actions.get(name,events).split()
    track['ratings'] = dict(realism=realism, usefulness=usefulness)
    track['review'] = 'review-for-replacement' if usefulness == 3 else 'unauditioned'
