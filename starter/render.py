"""Render Astra audition drafts from the repository root."""
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy import signal
from scipy.io import wavfile

import yard
import motion
import equipment

out = Path(__file__).parent
rate = 32000
rng = np.random.default_rng(421)
bank = []
sources = {Path(a['file']).stem: a for a in json.loads(Path('manifest.json').read_text())['assets']}
tau = 2 * np.pi


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def measure(x):
    result = subprocess.run(
        ['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(rate), '-ac', '1',
         '-i', '-', '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
        input=x.astype('<f4').tobytes(), stderr=subprocess.PIPE, check=True)
    log = result.stderr.decode()
    stats = json.loads(log[log.rindex('{'):log.rindex('}')+1])
    return float(stats['input_i']), float(stats['input_tp'])


def save(name, x, loop=False, source=None, group=None, description=None):
    x = signal.sosfilt(signal.butter(2, 32, 'high', fs=rate, output='sos'), x)
    if loop:
        # Fold the first half second onto the tail, preserving adjacent samples at wrap.
        n = rate // 2
        angle = np.linspace(0, np.pi / 2, n)
        x[-n:] = x[-n:] * np.cos(angle) + x[:n] * np.sin(angle)
        x = x[n:]
    else:
        x[:32] *= np.linspace(0, 1, 32)
        x[-1600:] *= np.linspace(1, 0, 1600)
    path = out / (name + '.wav')
    x = x / abs(x).max()
    gain = 10 ** ((-24 - measure(x)[0])/20)
    for _ in range(8):
        y = x * gain
        # Soft knee only for unusually tall transients.
        y = np.sign(y) * (np.minimum(abs(y), .5) + .18*np.tanh(np.maximum(abs(y)-.5, 0)/.18))
        pcm = np.round(y*32767).astype('<i2')
        loudness, peak = measure(pcm/32768)
        if abs(loudness+24) <= .1 and peak <= -2:
            break
        gain *= 10 ** ((-24-loudness)/20)
    else:
        raise ValueError((name, loudness, peak))
    wavfile.write(path, rate, pcm)
    if group is None:
        group, description = cues[name]
    bank.append(dict(id=name, file=path.name, seconds=len(x)/rate, loop=loop,
                     group=group, description=description, lufs=loudness, true_peak_dbtp=peak,
                     sha256=digest(path), source=source or 'Original synthesis by Astra, render.py',
                     review='unauditioned'))


for a in json.loads(Path('first-collection/manifest.json').read_text())['assets']:
    sources[a['id']] = dict(a, file='first-collection/'+a['path'])

for group, key, takes, description in [
    ('Harbour', 'Rotterdam_harbour_area_ambience', [('Rotterdam-quay',36,24),('Rotterdam-basin',6,19)], 'Rotterdam harbour background'),
    ('Terminal yard', 'WWS_ContainerTerminalatthePortofDortmund', [('Dortmund-yard',9,22),('Dortmund-dock',138,20)], 'Dortmund container operations'),
    ('STS gantry crane', 'WWS_Containershipgantrycrane', [('Gantry-crane',76,12),('Gantry-quayside',28,13)], 'Container ship loading at Rauma'),
    ('Mobile harbour crane', 'WWS_Mobileharbourcrane', [('Mobile-crane',14,10),('Mobile-Gottwald',32,11)], 'Gottwald HMK7408B at Rauma'),
    ('Reach stacker', 'WWS_Containerreachstackers', [('Reach-stacker',31,14),('Reach-Rauma',64,12)], 'SMV 4531 TB5 truck handling context'),
    ('Truck traffic', 'port-gdynia-lorries', [('Gdynia-road',8,14),('Gdynia-lorries',42,16)], 'Gdynia port lorry traffic'),
    ('Yard tractor drive', 'vehicle-ursus-driving', [('Ursus-drive',21,10)], 'Agricultural tractor substitute'),
    ('Yard tractor drive', 'vehicle-ursus-c328-driving', [('C328-drive',7,11)], 'C328 agricultural tractor substitute'),
    ('Yard tractor engine', 'vehicle-ursus-c328-engine', [('C328-engine',15,9)], 'C328 agricultural engine substitute'),
    ('Yard tractor engine', 'vehicle-ursus-c342-engine', [('C342-engine',11,10)], 'C342 prototype tractor substitute'),
]:
  for name, start, duration in takes:
    a = sources[key]
    assert digest(a['file']) == a['sha256']
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', a['file'], '-ss', str(start),
                                   '-t', str(duration+.5), '-ac', '1', '-ar', str(rate), '-f', 'f32le', '-'])
    x = np.frombuffer(raw, '<f4')
    assert len(x) == (duration+.5)*rate
    credit = {k: a[k] for k in ('file','sha256','creator','source_url','license','license_url','attribution','commercial_use')}
    credit.update(start=start, changes='Excerpt, mono resample, high-pass, loudness matching with soft peak control and 500 ms crossfade')
    save(name, x, True, credit, group, f'{description}, excerpt at {start} s')


def noise(t, low, high):
    y = signal.sosfilt(signal.butter(2, [low, high], 'bandpass', fs=rate, output='sos'),
                       rng.standard_normal(len(t)))
    return y / y.std()


def strike(t, pitch, decay):
    # Inharmonic shell modes and the short, bright contact transient.
    y = noise(t, 450, 8200) * np.exp(-t/.009)
    for f, amp in zip([66, 107, 181, 294, 481, 757, 1221, 2110, 3690],
                      [1, .72, .48, .4, .26, .21, .16, .13, .09]):
        y += amp * np.sin(tau*f*pitch*t) * np.exp(-t*(3+f/250)/decay)
    return y


cues = {
    'Landing-heavy': ('Container landing', 'Low four-corner thud with long steel resonance'),
    'Landing-square': ('Container landing', 'Close-spaced contacts for a level placement'),
    'Landing-light': ('Container landing', 'Higher, shorter shell ring for a light load'),
    'Twistlock-engage': ('Spreader lock', 'Latch followed by a tight double click'),
    'Twistlock-release': ('Spreader unlock', 'Double click followed by a return knock'),
    'Lock-pair': ('Spreader lock', 'Two lower clacks as the pins seat'),
    'Unlock-snap': ('Spreader unlock', 'Rapid spring return and short metallic tail'),
    'Reefer-fan': ('Reefer', 'Fan wash with a 50 Hz motor and harmonics'),
    'Air-brake': ('Truck brake', 'Valve knock followed by a short air discharge'),
    'Reverse-pulse': ('Reversing alarm', 'Single 1040 Hz beep per second'),
    'Vessel-horn': ('Vessel signal', 'Two-note sustained harbour blast'),
    'Couple-pin': ('Trailer coupling', 'Fifth wheel pin contact and latch'),
    'Couple-jaws': ('Trailer coupling', 'Heavy jaw closure with delayed rattle'),
}

for name, pitch, offsets, decay in [
    ('Lock-pair', 2.8, [0,.074], .44),
    ('Unlock-snap', 3.95, [0,.042,.066,.092], .25),
    ('Couple-pin', 1.91, [0,.155,.19], .59),
    ('Couple-jaws', 1.45, [0,.031,.24,.28], .72),
    ('Landing-heavy', .89, [0,.026,.087,.19], 1.35),
    ('Landing-square', 1.03, [0,.012,.053], 1),
    ('Landing-light', 1.24, [0,.043,.12], .72),
    ('Twistlock-engage', 4.3, [0,.118,.132], .31),
    ('Twistlock-release', 3.6, [0,.021,.193], .39),
]:
    t = np.arange(int(rate*(decay*1.55+.35))) / rate
    x = np.zeros_like(t)
    for i, delay in enumerate(offsets):
        j = round(rate*delay)
        x[j:] += .66**i * strike(t[:len(t)-j], pitch*rng.uniform(.96,1.04), decay)
    save(name, x)

t = np.arange(rate*8.5)/rate
fan = noise(t, 90, 850)*.44 + noise(t, 900, 4200)*.08
phase = tau*49.7*t + .24*np.sin(tau*.4*t)
save('Reefer-fan', fan*(1+.09*np.sin(phase/2)) + .45*np.sin(2*phase) +
     .23*np.sin(phase*3.04) + .12*np.sin(7*phase), True)
t = np.arange(rate*1.4)/rate
save('Air-brake', noise(t, 650, 7900)*(1-np.exp(-90*t))*np.exp(-4*t) +
     .55*strike(t, 2, .3))
t = np.arange(rate*1.5)/rate
save('Reverse-pulse', np.tanh(1.6*np.sin(tau*1040*t))*np.clip((t-.5)*90,0,1)*
     np.clip((.86-t)*55,0,1), True)
t = np.arange(rate*3)/rate
horn = sum(np.sin(tau*f*t + .14*np.sin(19*t))/i for base in [121, 153]
           for i in range(1,9) for f in [base*i])
save('Vessel-horn', horn*(1-np.exp(-10*t))*np.exp(-5*np.maximum(t-1.65,0)))

# Rotating machinery: fundamental, gear mesh, bearing noise and cyclic load.
t = np.arange(rate*6.5)/rate
for group, variants in [
    ('Reefer', [('Reefer-compressor',59,3,.54,'Compressor drone with broad airflow')]),
    ('Crane hoist', [('Hoist-loaded',84,7,.23,'Slow loaded winch and cable rasp'),
                     ('Hoist-empty',125,9,.12,'Faster high gear whine for an empty spreader')]),
    ('Trolley traverse', [('Trolley-rail',68,6,.43,'Steel wheels with rhythmic rail joints'),
                          ('Trolley-electric',102,8,.22,'Smooth traverse with motor whine')]),
    ('RTG yard crane', [('RTG-diesel',32,5,.48,'Rubber tyre gantry engine and tyre wash'),
                        ('RTG-electric',93,7,.32,'Electric yard gantry traction hum')]),
    ('RMG rail crane', [('RMG-roll',74,5,.45,'Low rail rumble with joints'),
                        ('RMG-transfer',115,9,.21,'Higher rail transfer gear tone')]),
    ('Straddle carrier', [('Straddle-low',28,4,.4,'Slow diesel crossing'),
                          ('Straddle-fast',42,6,.55,'Higher revs and tyre rush')]),
    ('AGV travel', [('AGV-creep',79,10,.18,'Low speed electric platform'),
                    ('AGV-cruise',136,8,.38,'Faster inverter and rolling noise')]),
    ('Forklift hydraulics', [('Forklift-lift',142,4,.38,'Mast pump under load'),
                             ('Forklift-lower',97,3,.68,'Return valve hiss and pump')]),
]:
    for name, hz, gear, wash, desc in variants:
        phase = tau*hz*t + 1.8*np.sin(tau*.52*t) + .22*np.sin(tau*3.3*t)
        motor = sum(np.sin(k*phase)/k**.85 for k in range(1,10))
        y = motor + .23*np.sin(gear*phase+.5*np.sin(phase))
        y += wash*noise(t, 75, 1500)*(1+.2*np.cos(.5*phase))
        if name.startswith(('RMG','Trolley-rail')):
            y += .55*noise(t,200,3200)*np.exp(-25*(t%.75))
        if hz < 50:
            y += noise(t,70,420)*np.maximum(0,np.sin(phase))**6
        save(name, y, True, group=group, description=desc)

t = np.arange(rate*2)/rate
def gate(start, end, fade=.015):
    return np.clip((t-start)/fade,0,1)*np.clip((end-t)/fade,0,1)

save('Brake-double', noise(t,400,5400)*(gate(.01,.31)+.68*gate(.37,1.23,.15)),
     group='Truck brake', description='Two-stage pneumatic exhaust')
save('Reverse-broadband', noise(t,800,3100)*(gate(.52,.83)+gate(1.27,1.58)), True,
     group='Reversing alarm', description='Broadband reversing bursts at 80 per minute')
for name, freq, envelope, group, desc in [
    ('Vessel-short', 92, gate(0,1.21,.19), 'Vessel signal', 'Short low ship horn'),
    ('Crane-bell', 622, gate(0,.43)+gate(.54,1.02), 'Crane start', 'Two bright warning tones'),
    ('Crane-buzzer', 275, gate(0,1.38), 'Crane start', 'Sustained low warning buzz'),
    ('Gate-pass', 740, gate(0,.1)+gate(.14,.24), 'Gate clearance', 'Quick double reader chirp'),
    ('Gate-clear', 988, gate(0,.32), 'Gate clearance', 'Single high clearance chime'),
    ('Gate-hold', 196, gate(0,.62), 'Gate rejection', 'Low sustained denial tone'),
    ('Gate-retry', 330, gate(0,.22)+gate(.29,.51), 'Gate rejection', 'Two short retry tones'),
]:
    phase = tau*freq*t + .08*np.sin(31*t)
    y = sum(np.sin(k*phase)/k for k in range(1,10))
    save(name, envelope*y, group=group, description=desc)

yard.render(sources, save, digest, rate)
motion.render(bank, out, save, rate)

bank.sort(key=lambda a: a['group'])
lines = ['# Astra sound index', '', 'All clips are audition drafts. See [pack notes](README.md) and [credits](bank.json).', '',
         '| Scenario | WAV | Origin | Playback | Description | Equipment | Realism | Sim use |', '|---|---|---|---|---|---|---|---|']
for a in bank:
    equipment.annotate(a)
    kind = 'Synth'
    if isinstance(a['source'], dict):
        kind = 'Hybrid' if a['source'].get('hybrid') else 'Field'
    mode = 'Loop' if a['loop'] else 'Once'
    lines.append(f"| {a['group']} | [{a['id']}]({a['file']}) | {kind} | {mode} · {a['seconds']:.2f}s | {a['description']} | {', '.join(a['equipment'])} | {a['ratings']['realism']}/5 | {a['ratings']['usefulness']}/5 |")
(out/'CATALOGUE.md').write_text('\n'.join(lines)+'\n')

(out/'bank.json').write_text(json.dumps(bank, indent=2, ensure_ascii=False)+'\n')
template = (out/'player.html.in').read_text()
(out/'index.html').write_text(template.replace('BANK_DATA', json.dumps(bank).replace('<', r'\u003c')))
