import hashlib
import json
from pathlib import Path
import unittest

from starter.equipment import labels, annotate

root = Path(__file__).resolve().parents[1] / 'starter'


class EquipmentTest(unittest.TestCase):
    def setUp(self):
        tracks = json.loads((root / 'bank.json').read_text())
        self.bank = {t['id']: t for t in tracks}
        self.assertEqual(len(self.bank), len(tracks))

    def test_metadata(self):
        for track in self.bank.values():
            with self.subTest(track=track['id']):
                generated = track.copy()
                annotate(generated)
                self.assertEqual(track, generated)
                self.assertTrue(track['equipment'] and track['events'])
                self.assertLessEqual(set(track['equipment']), labels.keys())
                for key in ['realism', 'usefulness']:
                    self.assertIn(track['ratings'][key], range(1, 6))
                self.assertEqual(hashlib.sha256((root / track['file']).read_bytes()).hexdigest(),
                                 track['sha256'])

    def test_curated_bank(self):
        self.assertEqual({p.name for p in root.glob('*.wav')},
                         {t['file'] for t in self.bank.values()})
        for t in self.bank.values():
            self.assertGreaterEqual(min(t['ratings'].values()), 3)
            self.assertEqual(t['review'] == 'review-for-replacement',
                             t['ratings']['usefulness'] == 3)
        short = [t for t in self.bank.values() if t['loop'] and t['seconds'] <= 4]
        for key in ('sts', 'asc', 'shc', 'truck', 'vessel', 'harbour'):
            self.assertTrue(any(key in t['equipment'] for t in short), key)
        for name in ('Gull-single', 'Gull-answer', 'Gull-flock'):
            self.assertFalse(self.bank[name]['loop'])

    def test_retired_edits(self):
        retired = json.loads((root / 'retired.json').read_text())
        self.assertTrue(set(retired).isdisjoint(self.bank))
        self.assertTrue(set(retired.values()).isdisjoint(t['sha256'] for t in self.bank.values()))

    def test_field_landings(self):
        clips = [self.bank[key] for key in ('Landing-heavy', 'Landing-square', 'Handling-thump')]
        self.assertEqual(len({t['source']['start'] for t in clips}), 3)
        for t in clips:
            self.assertFalse(t['loop'])
            self.assertFalse(t['source'].get('hybrid'))
            self.assertTrue(t['source']['attribution'])
            self.assertIn('contact', t['events'])

    def test_moves(self):
        moves = json.loads((root / 'moves.json').read_text())
        self.assertEqual(set(moves), {'sts', 'asc', 'shc', 'truck', 'vessel'})
        for key, move in moves.items():
            parts = [self.bank[name] for name in move['parts']]
            self.assertEqual(len(move['triggers']), 3)
            self.assertEqual([t['loop'] for t in parts], [False, True, False])
            for track in parts:
                self.assertIn(key, track['equipment'])
