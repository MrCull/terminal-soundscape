"""Measure delivered PCM independently of the renderer. Requires FFmpeg and NumPy."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import wave

import numpy as np

BANK = Path(__file__).resolve().parents[1]/'starter'


def check(track):
    path = BANK/track['file']
    result = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(path), '-af',
                             'loudnorm=print_format=json', '-f', 'null', '-'],
                            stderr=subprocess.PIPE, check=True, text=True)
    log = result.stderr
    stats = json.loads(log[log.rindex('{'):log.rindex('}')+1])
    level, peak = float(stats['input_i']), float(stats['input_tp'])
    if not (abs(level+24) <= .11 and peak <= -2):
        raise ValueError(f'{path}: {level} LUFS, {peak} dBTP')
    if track['loop']:
        with wave.open(str(path)) as wav:
            samples = np.frombuffer(wav.readframes(wav.getnframes()), '<i2').astype(float)
        # Flag an unusually large step at the wrap. Timbre and rhythm still need listening.
        if abs(samples[-1]-samples[0]) > np.percentile(abs(np.diff(samples)), 99.9):
            raise ValueError(f'{path}: discontinuity at wrap')
    return level, peak


if __name__ == '__main__':
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(check, json.loads((BANK/'bank.json').read_text())))
    print(len(rows), 'clips, LUFS', min(rows)[0], 'to', max(rows)[0],
          'max dBTP', max(p for _, p in rows))
