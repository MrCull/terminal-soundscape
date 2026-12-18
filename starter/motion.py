"""Independent movement stems made from single-source edits and motor models."""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from yard import fade

# Profile, source texture, shaft Hz, gear ratio, description of motion
profiles = [
    ('STS', 'Gantry-quayside', 73, 8, 'Quay trolley with wheel chatter'),
    ('ASC', 'Rail-jolt', 96, 7, 'Stacking crane rail drive with soft wheel knocks'),
    ('SHC', 'Reach-Rauma', 34, 5, 'Shuttle carrier diesel proxy with tyre rumble'),
    ('Truck', 'Gdynia-lorries', 42, 4, 'Road tractor with a pulsing exhaust'),
    ('Vessel', 'Breskens-departure', 23, 3, 'Ferry propeller wash standing in for a box ship'),
]


def render(bank, out, save, rate):
    rng = np.random.default_rng(203)
    originals = {a['id']: a for a in bank}
    for machine, base, hz, gear, desc in profiles:
        parent = originals[base]
        _, pcm = wavfile.read(out / parent['file'])
        texture = pcm / np.std(pcm)
        crane = machine in ('STS', 'ASC')
        ship = machine == 'Vessel'
        phases = (['pickup','carry','putdown'] if crane or machine == 'SHC'
                  else ['start','drive','stop'] if not ship else ['approach','berth','departure'])
        for i, phase in enumerate(phases):
            loop = i == 1
            length = (5.5 if machine in ('Truck','ASC') else 8.5) if loop else (4 if ship else 2)
            t = np.arange(int(rate*length))/rate
            def band(low, high):
                sos = signal.butter(2, [low,high], fs=rate, btype='bandpass', output='sos')
                x = signal.sosfilt(sos, rng.normal(size=len(t)))
                return x/np.std(x)
            ramp = np.clip((t-.18)/(length*.62), 0, 1)
            if ship:
                speed = [.98-.42*ramp, .51, .51+.59*ramp][i]
            else:
                speed = [.49+.51*ramp, 1, 1-.61*ramp][i]
            angle = 2*np.pi*hz*np.cumsum(speed*(1+.009*np.sin(4*t)+.003*np.sin(25*t)))/rate
            motor = sum(np.sin(angle*k)/k for k in range(1,6))
            if crane:
                motor = .5*motor + .38*np.sin(angle*gear+.32*np.sin(angle))
                motor += .27*band(230,2800)*np.exp(-22*(t % (.63 if machine=='STS' else .42)))
            else:
                motor += band(50,370)*(.24+.62*np.maximum(0,np.sin(angle))**4)
            # Extend the short wagon recording with a smooth reflected texture.
            bed = np.pad(texture,(0,len(t)),mode='reflect')[:len(t)]
            y = .67*bed + motor*speed + .17*band(120,1700)
            if not loop:
                y = fade(y,rate,.23,.5)
                if not ship:
                    hiss = band(580,4800)
                    at = .09 if i == 0 else 1.22
                    u = np.maximum(0,t-at)
                    y += (.85 if machine=='Truck' else .15)*hiss*(1-np.exp(-80*u))*np.exp(-u*6)
                    if machine != 'Truck':
                        # Offset corner contacts and pin recoil.
                        for delay, level in [(0,1),(.048,.65),(.19,.39)]:
                            u = np.maximum(0,t-at-delay)
                            ring = sum(np.sin(2*np.pi*f*u) for f in
                                       ([234,563,914] if i==0 else [76,139,318]))
                            y += level*(.68 if i==0 else 1.35)*(ring+(.43 if i==0 else .18)*hiss)*(1-np.exp(-950*u))*np.exp(-u*(31 if i==0 else 10))
            credit = dict(parent['source'], hybrid=True, parent=base)
            credit['changes'] += f' Layered {base} with variable shaft harmonics, filtered noise and phase envelope.'
            if len(texture)<len(t):
                credit['changes'] += ' Reflected texture to extend bed.'
            label = ['Latch and rising drive','Steady loaded travel','Run-down and corner impacts']
            if ship:
                label = ['Throttle easing off','Low auxiliary hum alongside','Propeller gathering speed']
            elif machine == 'Truck':
                label = ['Pull away','Steady rolling','Decelerate and vent air']
            # Consume the same seeded noise for the other machines, but only publish
            # the STS loop. The movement uses independent hoist and impact cues.
            if machine == 'STS' and not loop:
                continue
            group = 'STS gantry crane' if machine == 'STS' else machine+' movement'
            save(machine+'-'+phase, y, loop, credit, group, desc+'. '+label[i]+'.')
