"""Field edits and hybrids. Source offsets in seconds, named by manifest stem."""
import subprocess

import numpy as np
from scipy import signal

GANTRY = 'WWS_Containershipgantrycrane'
RAIL = 'aporee-53845-61563'
CAB = 'crane-soc-waste-cabin'
METAL = 'crane-soc-shipyard'
BELL = 'ship-wws-soldek-telegraph'
FERRY = 'aporee-46313-52612'
ICE = 'aporee-26652-30754'
STACK = 'WWS_Containerreachstackers'

# name, family, source, offset, length (before loop overlap), loop, low cut, listening cue
takes = [
    ('Rauma-warning', 'Crane start', 'WWS_Mobileharbourcrane', 4.86, 2.57, True, 750, 'Three clear pulses from a Gottwald mobile crane operation. Gantry travel proxy.'),
    ('Dortmund-warning', 'Crane start', 'WWS_ContainerTerminalatthePortofDortmund', 137.65, 2.0, True, 720, 'Distant pulsed warning at Dortmund container terminal with background movement.'),
    ('Handling-thump', 'Container landing', STACK, 23.89, .49, False, 50, 'Low impact during truck loading at Rauma. Exact contact unknown.'),
    ('Handling-click', 'Spreader lock', STACK, 24.51, .59, False, 220, 'Short metal catch after a loading impact. Lock proxy.'),
    ('Yard-diesel', 'Truck traffic', STACK, 13.45, 2.84, True, 40, 'Even engine texture recorded during truck handling. Individual vehicle unconfirmed.'),
    ('Bridge-drive', 'Trolley traverse', 'crane-wws-bridge', 8.55, 2.5, True, 80, 'Bridge crane motor under load. Trolley proxy.'),
    ('Shuttle-glide', 'AGV travel', ICE, 94, 3.5, True, 130, 'Smooth ice plant whir as a distant electric drive proxy.'),
    ('Dock-warning', 'Crane start', 'aporee-41806-47658', 252.53, 1.04, False, 310, 'Shorter Seahouses recovery signal for crane motion.'),
    ('Pump-hold', 'Forklift hydraulics', 'aporee-26870-30981', 105, 2.5, True, 120, 'Steady high motor buzz from a cooling plant for a hydraulic lift.'),
    ('Rail-glide', 'RMG rail crane', RAIL, 385, 3.5, True, 70, 'Continuous freight rolling texture for long gantry travel.'),
    ('RTG-roll', 'RTG yard crane', STACK, 71.9, 3.5, True, 46, 'Reach stacker engine in the yard as a rubber-tyred gantry proxy.'),
    ('Back-up', 'Reversing alarm', STACK, 67.32, 1.32, True, 930, 'Short warning chirp from the Rauma reach stacker yard. Direction unverified.'),
    ('Pin-seat', 'Spreader lock', GANTRY, 58.63, .68, False, 105, 'Single hollow contact from ship loading as a latch proxy.'),
    ('Pin-return', 'Spreader unlock', GANTRY, 51.18, .94, False, 175, 'Chattering series of contacts as pins withdraw. Ship loading proxy.'),
    ('Carrier-roll', 'Straddle carrier', STACK, 34, 3.5, True, 52, 'Reach stacker engine as a wheeled carrier travel bed.'),
    ('Fifth-wheel', 'Trailer coupling', STACK, 23.69, 1.25, False, 78, 'Two separated impacts during truck handling for a hitch closing.'),
    ('Trolley-glide', 'Trolley traverse', GANTRY, 82, 3.5, True, 90, 'Continuous crane texture for a trolley in motion.'),
    ('Valve-release', 'Truck brake', STACK, 16.41, .86, False, 1450, 'Brief hiss in truck handling traffic, high-passed to reduce engine noise. Brake proxy.'),
    ('Tug-drive', 'Yard tractor drive', 'port-gdynia-lorries', 53.1, 2.5, True, 52, 'Passing road lorry used for a terminal tug rolling under load.'),
    ('Tug-idle', 'Yard tractor engine', 'vehicle-ursus-c328-engine', 22, 3.2, True, 45, 'Dry diesel chatter from an Ursus C328 tractor. Yard tug idle proxy.'),

    ('Muggia-ripples', 'Waterline', 'aporee-19669-22848', 20, 4.5, True, 80, 'Light water bubbling over a soft distant motor. Quiet waterfront bed.'),
    ('Trieste-lapping', 'Waterline', 'aporee-19779-22967', 134, 3.5, True, 110, 'Water lapping against the quay with distant harbour traffic.'),
    ('Hobe-waves', 'Waterline', 'aporee-28762-33129', 63, 4.5, True, 95, 'Continuous breaking waves for an exposed waterfront.'),
    ('Gull-single', 'Harbour', 'aporee-54232-62000', 81.93, .68, False, 390, 'One short seagull cry at Reine. Trigger sparingly over light water.'),
    ('Gull-answer', 'Harbour', 'aporee-54232-62000', 82.69, 1.48, False, 350, 'Two rising gull calls above the Norwegian fishing harbour.'),
    ('Gull-flock', 'Harbour', 'aporee-54232-62000', 89.32, 2.22, False, 410, 'A brief chorus of seagulls for the outer harbour.'),
    ('Quay-klaxon', 'Crane start', 'aporee-41806-47658', 334.62, 1.18, False, 280, 'Movement warning from the Seahouses lifeboat recovery operation. Crane start proxy.'),
    ('Tractor-pull', 'Yard tractor drive', 'vehicle-ursus-c328-driving', 11.5, 2.58, True, 42, 'Moving Ursus C328 diesel with mechanical chatter, for yard tractor travel.'),
    ('Tractor-hum', 'Yard tractor engine', 'vehicle-ursus-c342-engine', 10, 3.65, True, 45, 'Heavier pulsing Ursus C342 tractor engine. Yard tug idle proxy.'),
    ('Rail-travel', 'RMG rail crane', RAIL, 379, 2.5, True, 55, 'Freight wheels rolling at Bratislava as a rail gantry travel substitute.'),
    ('STS-traverse', 'STS gantry crane', GANTRY, 34, 3.5, True, 55, 'Short machinery bed from the Rauma ship crane for trolley travel.'),
    ('Stacker-roll', 'Reach stacker', STACK, 68.82, 2.5, True, 55, 'Short travel texture from the reach stacker operation. Also suits a shuttle.'),
    ('Truck-idle', 'Truck traffic', 'port-gdynia-lorries', 35.9, 2.95, True, 40, 'Steady low rumble at the Gdynia lorry queue. Idle proxy with background traffic.'),
    ('Queue-release', 'Truck brake', 'port-gdynia-lorries', 16.34, 1.18, False, 1250, 'Short air release in Gdynia lorry traffic. Brake proxy, exact valve unknown.'),
    ('Truck-roll', 'Truck traffic', 'port-gdynia-lorries', 43, 3.5, True, 52, 'Gdynia road noise for short truck movements.'),
    ('Berth-hum', 'Vessel engine', FERRY, 34, 2.5, True, 38, 'Ferry diesel under load for low-speed ship motion.'),
    ('Cooler-air', 'Reefer', ICE, 115, 3.5, True, 68, 'Short steady ice plant fan for refrigerated stacks.'),
    ('Yard-distant', 'Terminal yard', 'aporee-18867-21882', 121, 4.5, True, 72, 'Distant industrial activity to sit behind water and gulls.'),

    ('Landing-heavy', 'Container landing', GANTRY, 68.71, 1.04, False, 45, 'Deep slam followed by a rolling second thump during ship loading at Rauma.'),
    ('Landing-square', 'Container landing', GANTRY, 61.11, .49, False, 66, 'Single blunt knock with a hollow steel tail at Rauma. Cut before the following squeal.'),
    ('Landing-light', 'Container landing', GANTRY, 21.13, .86, False, 85, 'Bright uneven pair of clacks with a short trailing chatter at Rauma.'),
    ('Quay-impact', 'Container landing', GANTRY, 78.59, 1.31, False, 85, 'A sharp knock and a second, higher rattle during loading at Rauma.'),
    ('Quay-hiss', 'Truck brake', GANTRY, 31.53, 1.1, False, 440, 'A short air release in the crane recording, useful as a brake substitute.'),
    ('Stacker-tail', 'Reach stacker', STACK, 88.12, 2.79, False, 54, 'A mechanical scrape ends with a low clunk in the reach stacker recording.'),
    ('Gothenburg-strike', 'Steel contact', METAL, 42.39, .85, False, 67, 'A bright strike with a short reflection at Gotenius shipyard.'),
    ('Gothenburg-return', 'Steel contact', METAL, 43.21, 1.91, False, 66, 'Two spaced knocks with a lighter return in between.'),
    ('Cab-toggle', 'Cab controls', CAB, 13.01, .86, False, 170, 'Small mechanical click in a waste crane cabin.'),
    ('Cab-detent', 'Cab controls', CAB, 14.77, .91, False, 150, 'A heavier double click over a soft motor bed.'),
    ('Telegraph-double', 'Engine telegraph', BELL, .79, 1.55, False, 140, 'Two close bell strikes from the Sołdek engine telegraph.'),
    ('Telegraph-triple', 'Engine telegraph', BELL, 2.36, 2.25, False, 140, 'Three strikes with a long bright decay.'),
    ('Rail-squeal', 'Rail shunting', RAIL, 134.82, 3.72, False, 70, 'Sharp wheel squeal and clatter at Bratislava cargo port.'),
    ('Rail-jolt', 'Rail shunting', RAIL, 381.24, 2.72, False, 43, 'Hollow wagon knocks over a rolling motor sound.'),
    ('Ferry-chains', 'Deck machinery', 'aporee-31096-35743', 20.65, 7.5, True, 105, 'Light intermittent rattling from a ferry with the engine bass rolled off.'),
    ('Ice-hall', 'Reefer', ICE, 112, 10.5, True, 46, 'An ice plant in Magong supplies a broad cooling fan substitute.'),
    ('Ice-motor', 'Reefer', 'aporee-26870-30981', 101, 10.5, True, 42, 'Lower machinery pulse from a second ice factory recording.'),
    ('Hobe-tide', 'Waterline', 'aporee-28762-33129', 116, 14.5, True, 76, 'Close splashes against the edge of Hobe fishing port.'),
    ('Trieste-wash', 'Waterline', 'aporee-19779-22967', 90, 13.5, True, 76, 'Irregular sloshing and a distant ship at Molo 4.'),
    ('Muggia-channel', 'Waterline', 'aporee-19669-22848', 47, 14.5, True, 40, 'Soft ripples with a low passing engine across the channel.'),
    ('Rockaway-diesel', 'Vessel engine', FERRY, 30, 9.5, True, 33, 'NYC ferry diesel with audible pitch movement and hull vibration.'),
    ('Breskens-departure', 'Vessel engine', 'aporee-42868-48871', 181, 12.5, True, 35, 'Low beating propeller texture from a departing ferry.'),
    ('Niehl-evening', 'Terminal yard', 'aporee-18867-21882', 110, 18.5, True, 40, 'Distant container yard traffic with occasional ticks at Cologne.'),
]


def excerpt(a, start, duration, cutoff, rate):
    raw = subprocess.check_output([
        'ffmpeg', '-loglevel', 'error', '-i', a['file'], '-af', f'aresample={rate},atrim=start_sample={round(start*rate)}:end_sample={round((start+duration)*rate)}',
        '-ac', '1', '-ar', str(rate), '-f', 'f32le', '-'])
    x = np.frombuffer(raw, '<f4')
    assert len(x) == round(duration*rate), (a['file'], len(x))
    sos = signal.butter(3, cutoff, 'highpass', fs=rate, output='sos')
    x = signal.sosfilt(sos, x)
    return x / np.std(x)


def fade(x, rate, attack=.025, release=.21):
    t = np.arange(len(x))/rate
    return x * np.minimum(1, t/attack) * np.minimum(1, t[::-1]/release)


def render(sources, save, digest, rate):
    cache = {}
    credits = {}
    for name, group, key, start, length, loop, cutoff, description in takes:
        a = sources[key]
        assert digest(a['file']) == a['sha256'] and a['commercial_use'] in ('allowed', True)
        x = excerpt(a, start, length, cutoff, rate)
        cache[name] = x
        credit = {k: a[k] for k in ('file', 'sha256', 'creator', 'source_url', 'license',
                                     'license_url', 'attribution', 'commercial_use')}
        edit = '500 ms loop crossfade' if loop else 'edge fades'
        credit.update(start=start, length=length, changes=f'Mono excerpt, {cutoff} Hz low cut, {edit}, loudness match and peak control.')
        if name == 'Back-up':
            # Keep the recorded warning and its first overtone above the engine.
            def isolate(hz):
                band = signal.butter(3, [hz-75, hz+75], fs=rate, btype='bandpass', output='sos')
                return signal.sosfilt(band, x)
            x = isolate(1200) + .35*isolate(2400)
            # Retain one warning pulse and leave a gap across the loop seam.
            time = np.arange(len(x))/rate
            x *= np.clip((time-.56)/.03, 0, 1)*np.clip((1.03-time)/.05, 0, 1)
            credit['changes'] += ' Isolated bands around 1.2 and 2.4 kHz, gated a single pulse.'
        credits[name] = credit
        save(name, x if loop else fade(x, rate), loop, credit, group, description)

    # Each design uses a single credited field source plus procedurally generated layers.
    def hybrid(name, group, base, x, description, edit, loop=False):
        credit = dict(credits[base], hybrid=True)
        credit['changes'] += ' ' + edit
        save(name, x, loop, credit, group, description)

    # Leave half a second before the pulse for save() to fold onto the tail.
    for name, base, period in [('Gantry-pulse', 'Dock-warning', 1.8),
                               ('Gantry-call', 'Quay-klaxon', 2.5)]:
        pulse = fade(cache[base], rate, .03, .24)
        y = np.zeros(round((period+.5)*rate))
        y[rate//2:rate//2+len(pulse)] = pulse
        credit = dict(credits[base])
        credit['changes'] += f' Padded to a {period} s cycle with a silent wrap.'
        save(name, y, True, credit, 'Crane start',
             f'Seahouses recovery horn every {period} s as a gantry travel warning proxy.')

    # Lower a recorded movement horn to approximate a small workboat signal.
    horn = cache['Quay-klaxon']
    y = signal.resample_poly(horn[:int(.79*rate)], 3, 1)
    hybrid('Workboat-call', 'Vessel signal', 'Quay-klaxon', fade(y, rate, .18, .55),
           'Low harbour signal made from a slowed recovery klaxon. Workboat proxy.',
           'Resampled to one third speed with a softened tail.')

    short = signal.resample_poly(cache['Dock-warning'][:int(.69*rate)], 5, 2)
    hybrid('Harbour-toot', 'Vessel signal', 'Dock-warning', fade(short, rate, .13, .38),
           'Short higher-pitched harbour call for manoeuvring. Recovery horn proxy.',
           'Trimmed and slowed to 40 percent speed.')

    rng = np.random.default_rng(9127)
    for name, group, base, speed, gaps, body, description in [
        ('Box-loaded', 'Container landing', 'Gothenburg-strike', .68, [0,.061,.102,.226], 58, 'Loaded box. A dull first contact gives way to a short corner rattle.'),
        ('Box-empty', 'Container landing', 'Gothenburg-return', 1.22, [0,.048,.172], 106, 'Empty box. Thin wall resonance and a loose second bounce.'),
        ('Box-settle', 'Container landing', 'Quay-impact', .84, [0,.12], 73, 'Uneven placement with a low settling thud and deck reflections.'),
        ('Latch-seated', 'Spreader lock', 'Cab-detent', .72, [0,.085,.14], 167, 'Three damped latch clicks with a low pin knock.'),
        ('Latch-open', 'Spreader unlock', 'Cab-toggle', 1.16, [0,.184], 210, 'Light spring return followed by a second pin.'),
        ('Chassis-catch', 'Trailer coupling', 'Rail-jolt', 1.08, [0,.067,.244], 86, 'Rail impact reshaped into the heavy catch of a chassis coupling.'),
        ('Chain-tension', 'Deck machinery', 'Ferry-chains', 1.38, [0,.28,.49], 144, 'Short gathering chain effect with three uneven pulls.'),
    ]:
        x = cache[base]
        onset = np.argmax(abs(x[:int(.52*rate)]) > .32*max(abs(x[:int(.52*rate)])))
        x = x[max(0,onset-int(.018*rate)):]
        t = np.arange(round(rate*(1.85 if body < 120 else 1.1)))/rate
        y = np.zeros_like(t)
        for i, gap in enumerate(gaps):
            u = np.maximum(0, t-gap)
            strike = np.interp(u*rate*speed*rng.uniform(.95,1.05), np.arange(len(x)), x, right=0)
            hit = strike*np.exp(-u*6)
            for f in (1,1.58,2.14,3.37,5.29,8.01):
                hit += 1.5/f*np.sin(2*np.pi*(body*f*u+0.09*(1-np.exp(-u*60))))*np.exp(-u*(5+f)*body/90)
            y += (t>=gap)*hit*.59**i
        for delay in [.029,.067,.113]:
            n = int(rate*delay)
            y[n:] += .12*y[:-n].copy()
        if name == 'Chain-tension':
            # Retain the individual links. Suppress the low modes that mask them.
            links = signal.sosfilt(signal.butter(3, 700, 'highpass', fs=rate, output='sos'), x)
            y = .09*y + np.interp(t*rate*1.12, np.arange(len(links)), links)/np.std(links)
        hybrid(name, group, base, fade(y,rate,.002), description,
               'Retimed transients with synthetic shell modes and early reflections.')

    for name, group, base, hz, sweep, desc in [
        ('Hoist-take-up','Crane hoist','Ice-hall',67,1.7,'Winch ramps up under load and brakes to a stop.'),
        ('Hoist-pay-out','Crane hoist','Ice-motor',97,1.18,'Lowering run with a softer coast down.'),
        ('Shuttle-approach','AGV travel','Niehl-evening',139,1.15,'Electric shuttle passing the listener, with tyre noise.'),
        ('Carrier-pass','Straddle carrier','Rockaway-diesel',39,1.4,'Heavy diesel pass with a falling pitch at the closest point.'),
        ('Gantry-crossing','RTG yard crane','Ice-hall',54,1.28,'Yard crane crossing, low geared drive with a wide noise bed.'),
        ('Forks-rise','Forklift hydraulics','Ice-motor',155,1.52,'Hydraulic pump builds pressure, holds, then releases.'),
        ('Trolley-run','Trolley traverse','Ferry-chains',91,1.75,'Rail trolley starts, rattles across the beam and slows.'),
    ]:
        x = cache[base][:rate*6]
        t = np.arange(len(x))/rate
        distance = np.hypot(1,(t-3)*1.23)
        if name in ('Carrier-pass','Shuttle-approach','Gantry-crossing'):
            speed = 1-.074*np.gradient(distance)*rate
            env = distance**-1.6
        else:
            env = np.minimum(1,t/1.25)*np.minimum(1,(6-t)/1.48)
            speed = .54 + .46*env
        p = 2*np.pi*hz*sweep*np.cumsum(speed)/rate
        gear = np.sin(5*p + .32*np.sin(p))
        motor = np.sin(p) + .44*np.sin(2*p) + .28*gear + .13*np.sin(11*p)
        bed = np.interp(np.cumsum(speed),np.arange(len(x)),x)
        y = env*(bed + .55*motor)
        hybrid(name,group,base,fade(y,rate,.55,.64),desc,
               'Variable playback rate, motor harmonics and distance envelope.')
