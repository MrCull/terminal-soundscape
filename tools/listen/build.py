"""Assemble the static listening room, including WAVs and real waveform peaks."""
import argparse
import array
import json
from pathlib import Path
import shutil
import sys
import wave

here = Path(__file__).resolve().parent
bank = here.parents[1] / 'starter'
sys.path.insert(0, str(bank))
from equipment import labels

groups = {
    'Cranes': 'STS movement|ASC movement|Crane hoist|STS gantry crane|RTG yard crane|RMG rail crane|Mobile harbour crane|Trolley traverse|Cab controls',
    'Containers': 'Container landing|Spreader lock|Spreader unlock|Steel contact|Reefer',
    'Vehicles': 'Truck movement|SHC movement|Yard tractor engine|Yard tractor drive|Truck traffic|Truck brake|Trailer coupling|Reach stacker|AGV travel|Straddle carrier|Forklift hydraulics',
    'Port & rail': 'Rail shunting|Terminal yard|Harbour|Waterline',
    'Vessels': 'Vessel movement|Vessel engine|Deck machinery|Vessel signal|Engine telegraph',
    'Signals': 'Crane start|Gate clearance|Gate rejection|Reversing alarm',
}
featured = ['Landing-heavy','Landing-square','Landing-light','Box-loaded','Hoist-take-up','Quay-impact','Rockaway-diesel','Telegraph-double',
            'Carrier-pass','Hobe-tide','Rail-squeal','Latch-seated','Box-empty','Trolley-run',
            'Niehl-evening','Chain-tension','Ice-hall','Quay-klaxon','Gull-single']
scenes = [
    ('Sheltered basin','ship',[('Muggia-ripples',0,.48),('Gull-single',7,.085)]),
    ('Working quay','crane',[('Trieste-lapping',0,.44),('Yard-distant',0,.18),('Gull-answer',5,.08)]),
    ('Outer harbour','yard',[('Hobe-waves',0,.39),('Muggia-channel',0,.18),('Gull-flock',10,.065)]),
    ('Quayside lift', 'crane', [('Niehl-evening',0,.26),('Quay-klaxon',1,.42),('Hoist-pay-out',2,.64),
                               ('Box-loaded',7.45,.91),('Latch-open',9,.77),('Hoist-take-up',10,.52)]),
    ('Yard transfer','yard',[('Ice-hall',0,.17),('Carrier-pass',.2,.69),('Reverse-pulse',5,.26),
                            ('Quay-hiss',8,.55),('Chassis-catch',9,.78),('Shuttle-approach',10,.63)]),
    ('Harbour departure','ship',[('Hobe-tide',0,.35),('Telegraph-double',.7,.35),
                                 ('Breskens-departure',2,.55),('Workboat-call',5,.52),('Gull-answer',8,.23)]),
    ('Morning tide','ship',[('Muggia-channel',0,.35),('Trieste-lapping',0,.12),('Gull-single',11,.05)]),
    ('Night shift','crane',[('Yard-distant',0,.18),('Muggia-channel',0,.24),('Berth-hum',3,.09)]),
    ('Quiet basin','yard',[('Trieste-wash',0,.19),('Hobe-tide',0,.055)]),
]


def build(dest):
    dest.mkdir(exist_ok=True, parents=True)
    for f in here.iterdir():
        if f.suffix in ('.js', '.css', '.html', '.svg'):
            shutil.copy(f,dest)
    tracks = json.loads((bank/'bank.json').read_text())
    for a in tracks:
        a['category'] = next(g for g,v in groups.items() if a['group'] in v.split('|'))
        a['kind'] = ('Synth' if isinstance(a['source'],str) else
                     'Hybrid' if a['source'].get('hybrid') else 'Field')
        path = bank/a['file']
        shutil.copy(path,dest)
        with wave.open(str(path)) as wav:
            pcm = array.array('h',wav.readframes(wav.getnframes()))
        if sys.byteorder == 'big':
            pcm.byteswap()
        step = len(pcm)/144
        peaks = [max(map(abs,pcm[int(i*step):int((i+1)*step)])) for i in range(144)]
        hi = max(peaks)
        a['wave'] = [round(100*(p/hi)**.73) for p in peaks]
    ids = {a['id'] for a in tracks}
    assert set(featured) <= ids
    assert all(name in ids for _,_,layers in scenes for name,_,_ in layers)
    tracks.sort(key=lambda a: featured.index(a['id']) if a['id'] in featured else len(featured))
    moves = json.loads((bank/'moves.json').read_text())
    pack = json.loads((bank.parent/'packs/terminal-twin/manifest.json').read_text())
    for key, profile in pack['profiles'].items():
        for t in tracks:
            if t['id'] in profile['choices']:
                t['twin'] = key
    data = dict(pack=pack, equipment=labels, moves=moves, tracks=tracks, scenes=scenes, categories=list(groups))
    (dest/'library.json').write_text(json.dumps(data,ensure_ascii=False))


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('destination',type=Path)
    build(cli.parse_args().destination)
