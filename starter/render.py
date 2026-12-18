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


cues = {
    'Reefer-fan': ('Reefer', 'Fan wash with a 50 Hz motor and harmonics'),
    'Reverse-pulse': ('Reversing alarm', 'Single 1040 Hz beep per second'),
}

t = np.arange(rate*8.5)/rate
fan = noise(t, 90, 850)*.44 + noise(t, 900, 4200)*.08
phase = tau*49.7*t + .24*np.sin(tau*.4*t)
save('Reefer-fan', fan*(1+.09*np.sin(phase/2)) + .45*np.sin(2*phase) +
     .23*np.sin(phase*3.04) + .12*np.sin(7*phase), True)
t = np.arange(rate*1.5)/rate
save('Reverse-pulse', np.tanh(1.6*np.sin(tau*1040*t))*np.clip((t-.5)*90,0,1)*
     np.clip((.86-t)*55,0,1), True)
t = np.arange(rate*2)/rate
def gate(start, end, fade=.015):
    return np.clip((t-start)/fade,0,1)*np.clip((end-t)/fade,0,1)

for name, freq, envelope, group, desc in [
    ('Reader-error', 825, gate(.01,.09)+gate(.15,.23)+gate(.29,.56), 'Gate rejection', 'Two short reader chirps and a longer error tone.'),
    ('Gate-denied', 660, gate(.01,.11)+gate(.18,.28)+gate(.35,.45), 'Gate rejection', 'Three rapid reader chirps for a failed check.'),
    ('Gate-pass', 740, gate(0,.1)+gate(.14,.24), 'Gate clearance', 'Quick double reader chirp'),
    ('Gate-clear', 988, gate(0,.32), 'Gate clearance', 'Single high clearance chime'),
]:
    phase = tau*freq*t + .08*np.sin(31*t)
    y = sum(np.sin(k*phase)/k for k in range(1,10))
    save(name, envelope*y, group=group, description=desc)

yard.render(sources, save, digest, rate)
motion.render(bank, out, save, rate)

bank.sort(key=lambda a: a['group'])
lines = ['# Astra sound index', '', 'All clips are audition drafts. See [pack notes](README.md) and [credits](bank.json).', '',
         '| Scenario | WAV | Origin | Playback | Description | Equipment | Realism | Sim use | Review |', '|---|---|---|---|---|---|---|---|---|']
for a in bank:
    equipment.annotate(a)
    if min(a['ratings'].values()) <= 2:
        raise ValueError(f"Below library threshold: {a['id']}")
    kind = 'Synth'
    if isinstance(a['source'], dict):
        kind = 'Hybrid' if a['source'].get('hybrid') else 'Field'
    mode = 'Loop' if a['loop'] else 'Once'
    lines.append(f"| {a['group']} | [{a['id']}]({a['file']}) | {kind} | {mode} · {a['seconds']:.2f}s | {a['description']} | {', '.join(a['equipment'])} | {a['ratings']['realism']}/5 | {a['ratings']['usefulness']}/5 | {a['review']} |")
(out/'CATALOGUE.md').write_text('\n'.join(lines)+'\n')

(out/'bank.json').write_text(json.dumps(bank, indent=2, ensure_ascii=False)+'\n')
template = (out/'player.html.in').read_text()
(out/'index.html').write_text(template.replace('BANK_DATA', json.dumps(bank).replace('<', r'\u003c')))
