import hashlib
from pathlib import Path
import tempfile
import unittest

from tools import twin


class TwinTest(unittest.TestCase):
    def setUp(self):
        self.spec = twin.read(twin.PACK/'manifest.json')
        self.tracks = {t['id']: t for t in twin.read(twin.BANK/'bank.json')}

    def test_mixer_contract(self):
        # From soundMixer.ts and positionalSound.ts at the documented mixer revision.
        expected = {
            'gantryAlarm': ('gantry-alarm.wav', True, 'sts asc', 'gantrying'),
            'motorWhine': ('motor-whine.wav', True, 'sts asc', 'working'),
            'twistlock': ('twistlock.wav', False, 'sts asc shc', 'locking unlocking'),
            'landingThud': ('landing-thud.wav', False, 'sts asc shc', 'landing'),
            'reverseBeeper': ('reverse-beeper.wav', True, 'shc truck', 'reversing'),
            'truckEngine': ('truck-engine.wav', True, 'truck', 'idle driving'),
            'airBrake': ('air-brake.wav', False, 'truck', 'braking'),
            'harbourAmbience': ('harbour-ambience.wav', True, 'harbour', 'idle'),
        }
        profiles = self.spec['profiles']
        self.assertEqual(profiles.keys(), expected.keys())
        seen = set()
        for key, p in profiles.items():
            self.assertEqual((p['file'], p['loop'], ' '.join(p['machines']),
                              ' '.join(p['states'])), expected[key])
            self.assertEqual(p.get('positional', True), key != 'harbourAmbience')
            self.assertGreaterEqual(len(set(p['choices'])), 2)
            self.assertFalse(seen.intersection(p['choices']))
            seen.update(p['choices'])

    def test_export(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)/'preview'
            twin.build(out)
            data = twin.read(out/'manifest.json')
            self.assertEqual(data['status'], 'audition')
            files = list((out/'sounds').glob('*.wav'))
            self.assertEqual(len(files), 8)
            self.assertEqual({f.name for f in files}, twin.read(out/'credits.json').keys())
            for row in data['profiles'].values():
                self.assertTrue(row['playback'].strip())
                self.assertEqual(row['description'], self.tracks[row['id']]['description'])
                digest = hashlib.sha256((out/'sounds'/row['file']).read_bytes()).hexdigest()
                self.assertEqual(row['sha256'], digest)
            with self.assertRaises(FileExistsError):
                twin.build(out)

    def test_release_requires_current_review(self):
        def release():
            return twin.assemble(self.spec, reviews, self.tracks, release=True)
        reviews = {}
        with self.assertRaisesRegex(ValueError, 'Human review'):
            release()
        for key, p in self.spec['profiles'].items():
            name = p['choices'][0]
            reviews[key] = dict(id=name, sha256=self.tracks[name]['sha256'], approved=True,
                                reviewer='Test', notes='Test only', loopChecked=True)
        self.assertEqual(release()[0]['status'], 'release')
        for field, value in [('sha256', 'stale'), ('reviewer', ' '), ('loopChecked', False),
                             ('id', 'another'), ('approved', False)]:
            old = reviews['motorWhine'][field]
            reviews['motorWhine'][field] = value
            with self.assertRaisesRegex(ValueError, 'motorWhine'):
                release()
            reviews['motorWhine'][field] = old

    def test_invalid_loop(self):
        self.spec['profiles']['motorWhine']['choices'].append('Trolley-run')
        with self.assertRaisesRegex(ValueError, 'incompatible'):
            twin.assemble(self.spec, {}, self.tracks)

    def test_feedback(self):
        from tools.review import report, validate
        name = 'Rauma-warning'
        row = dict(sha256=self.tracks[name]['sha256'], verdict='Replace', notes='Test')
        data = dict(reviewer='Test', version=self.spec['version'], reviews={name: row})
        result = report(self.spec, self.tracks, validate(data, self.spec, self.tracks))
        self.assertEqual(result['cues']['gantryAlarm']['flagged'], [name])
        low = dict(row, verdict='Unrated', overall='2')
        feedback = validate(dict(data, reviewer='', reviews={name: low}), self.spec, self.tracks)
        self.assertIn(name, report(self.spec, self.tracks, feedback)['replacementQueue'])
        self.assertIn(['Fifth-wheel', 'Handling-thump'], result['overlappingExcerpts']
                      + [pair[::-1] for pair in result['overlappingExcerpts']])
        for key, value in [('sha256', 'obsolete'), ('verdict', 'Approved'), ('realism', '6')]:
            with self.assertRaises(ValueError):
                validate(dict(data, reviews={name: dict(row, **{key: value})}),
                         self.spec, self.tracks)
