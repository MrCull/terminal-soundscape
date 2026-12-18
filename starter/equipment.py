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
    'Landing-heavy':(4,4), 'Landing-square':(4,4), 'Landing-light':(3,4),
    'Box-loaded':(3,4), 'Box-empty':(3,4), 'Box-settle':(3,4),
    'Quay-impact':(4,4), 'Latch-seated':(4,5), 'Latch-open':(4,5),
    'Hoist-take-up':(4,4), 'Hoist-pay-out':(4,4), 'Carrier-pass':(4,3),
    'Rauma-horn':(3,2), 'Dortmund-pair':(3,2), 'Niehl-gull':(5,2),
    'Nixe-whistle':(2,2), 'Quay-hiss':(3,4), 'Trolley-run':(4,4),
    'Ice-hall':(3,3), 'Ice-motor':(3,3), 'Niehl-evening':(5,5),
    'Shuttle-approach':(3,3), 'Stacker-tail':(4,4), 'Muggia-channel':(5,5)
}
# Auditioned synth sketches. A recognisable trigger can still sound artificial.
synth_scores = {
    **dict.fromkeys('Lock-pair Unlock-snap Twistlock-engage Twistlock-release Couple-pin Couple-jaws'.split(), (1,2)),
    **dict.fromkeys('AGV-creep AGV-cruise Hoist-loaded Hoist-empty RTG-electric Trolley-electric Vessel-horn Vessel-short'.split(), (1,2)),
    **dict.fromkeys('Forklift-lift Forklift-lower RMG-roll RMG-transfer RTG-diesel Straddle-low Straddle-fast Trolley-rail Reefer-compressor'.split(), (2,3)),
    **dict.fromkeys('Air-brake Brake-double Crane-bell Crane-buzzer Gate-hold Gate-retry'.split(), (2,3)),
    'Reefer-fan': (3,4), 'Reverse-pulse': (3,4), 'Reverse-broadband': (2,4),
    'Gate-pass': (3,4), 'Gate-clear': (3,4),
}
actions = {
    'Hoist-take-up':'pickup lift', 'Hoist-pay-out':'lower putdown',
    'Forklift-lower':'lower', 'Stacker-tail':'stop', 'Hoist-loaded':'lift carry',
    'Hoist-empty':'return', 'Breskens-departure':'departure'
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
    track['equipment'] = machines.split()
    track['events'] = actions.get(name,events).split()
    track['ratings'] = dict(realism=realism, usefulness=usefulness)
