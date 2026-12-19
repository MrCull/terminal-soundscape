"""Export exactly one WAV per Terminal Twin mixer profile."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'packs/terminal-twin'
BANK = ROOT / 'starter'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')


def assemble(spec, reviews, tracks, release=False):
    output = {}
    credits = {}
    coverage = {}
    for kind, profile in spec['profiles'].items():
        selected, *others = profile['choices']
        for name in [selected, *others]:
            t = tracks[name]
            if (t['loop'] != profile['loop'] or
                    not set(profile['machines']).issubset(t['equipment'])):
                raise ValueError(f'{kind}: incompatible clip {name}')
        track = tracks[selected]
        source = track['source']
        if isinstance(source, dict) and (source['commercial_use'] not in (True, 'allowed')
                                        or not source['attribution'] or not source['changes']):
            raise ValueError(f'{selected}: incomplete rights or credit')
        if track['review'] == 'review-for-replacement':
            raise ValueError(f'{selected}: choose a stronger default')
        digest = hashlib.sha256((BANK / track['file']).read_bytes()).hexdigest()
        if digest != track['sha256']:
            raise ValueError(f'{selected}: stale bank hash')
        decision = reviews.get(kind, {})
        approved = (decision.get('approved') is True and decision.get('id') == selected
                    and (not profile['loop'] or decision.get('loopChecked') is True)
                    and decision.get('sha256') == digest
                    and all(isinstance(decision.get(k), str) and decision[k].strip()
                            for k in ('reviewer', 'notes')))
        coverage[kind] = dict(selected=selected, approved=approved, alternatives=others,
                              note=profile['note'])
        output[kind] = dict(file=profile['file'], loop=profile['loop'],
                            positional=profile.get('positional', True),
                            machines=profile['machines'], states=profile['states'],
                            id=selected, sha256=digest, seconds=track['seconds'],
                            description=track['description'], playback=profile['note'])
        credits[profile['file']] = source
    pending = [k for k, row in coverage.items() if not row['approved']]
    if release and pending:
        raise ValueError('Human review required for ' + ', '.join(pending))
    manifest = dict(version=spec['version'], mixerBlob=spec['mixerBlob'],
                    status='release' if release else 'audition', profiles=output)
    return manifest, credits, coverage


def build(dest, release=False):
    tracks = {t['id']: t for t in read(BANK/'bank.json')}
    manifest, credits, coverage = assemble(read(PACK/'manifest.json'), read(PACK/'reviews.json'),
                                          tracks, release)
    dest.mkdir(parents=True, exist_ok=False)
    (dest/'sounds').mkdir()
    for row in manifest['profiles'].values():
        shutil.copyfile(BANK/tracks[row['id']]['file'], dest/'sounds'/row['file'])
    write(dest/'manifest.json', manifest)
    write(dest/'credits.json', credits)
    write(dest/'coverage.json', coverage)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('destination', type=Path)
    cli.add_argument('--release', action='store_true')
    args = cli.parse_args()
    build(args.destination, args.release)
