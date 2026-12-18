"""Validate listening-room feedback and rank recording gaps without granting approval."""
import argparse
from pathlib import Path

if __package__:
    from .twin import BANK, PACK, read, write
else:
    from twin import BANK, PACK, read, write


def validate(data, spec, tracks):
    if data.get('version') != spec['version'] or not isinstance(data.get('reviews'), dict):
        raise ValueError('Expected a review export for the current pack')
    if not isinstance(data.get('reviewer'), str):
        raise ValueError('Expected a reviewer field')
    for name, review in data['reviews'].items():
        if name not in tracks or review.get('sha256') != tracks[name]['sha256']:
            raise ValueError(f'{name}: unknown or changed recording')
        if review.get('verdict') not in (None, 'Unrated', 'Keep', 'Replace', 'Reject'):
            raise ValueError(f'{name}: invalid verdict')
        if not isinstance(review.get('notes'), str):
            raise ValueError(f'{name}: missing notes field')
        for key in ('overall', 'realism', 'usefulness'):
            if review.get(key) not in (None, '—', '1', '2', '3', '4', '5'):
                raise ValueError(f'{name}: invalid {key}')
    return data['reviews']


def report(spec, tracks, reviews):
    def flagged(name):
        r = reviews.get(name, {})
        return r.get('overall') in ('1','2') or r.get('verdict') in ('Replace','Reject')

    cues = {}
    for key, profile in spec['profiles'].items():
        choices = profile['choices']
        masters = {tracks[i]['source']['sha256'] for i in choices
                   if isinstance(tracks[i]['source'], dict)}
        cues[key] = dict(takes=len(choices), recordings=len(masters),
                         needsMoreSources=len(masters) < 2,
                         flagged=[i for i in choices if flagged(i)])
    # Related edits may be intentional. Report overlap for inspection, never auto-delete.
    intervals = {}
    overlap = []
    for name, t in tracks.items():
        source = t['source']
        if isinstance(source, str) or 'start' not in source:
            continue
        start = source['start']
        end = start + source.get('length', t['seconds'] + (.5 if t['loop'] else 0))
        prior = intervals.setdefault(source['sha256'], [])
        for first, last, other in prior:
            fraction = (min(end,last)-max(start,first))/min(last-first,end-start)
            if fraction >= .8:
                overlap.append([other, name])
        prior.append((start, end, name))
    return dict(cues=cues, overlappingExcerpts=overlap,
                replacementQueue=[i for i,t in tracks.items()
                                  if flagged(i) or t['review']=='review-for-replacement'],
                listeningFeedback=reviews)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output', type=Path)
    cli.add_argument('--feedback', type=Path)
    args = cli.parse_args()
    if args.output.exists():
        cli.error('Choose a new output path')
    spec = read(PACK/'manifest.json')
    tracks = {t['id']: t for t in read(BANK/'bank.json')}
    feedback = read(args.feedback) if args.feedback else None
    reviews = validate(feedback, spec, tracks) if args.feedback else {}
    write(args.output, dict(report(spec, tracks, reviews), version=spec['version'],
                            reviewer=feedback['reviewer'] if feedback else None))
