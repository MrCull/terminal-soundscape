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

    def test_moves(self):
        moves = json.loads((root / 'moves.json').read_text())
        self.assertEqual(set(moves), {'sts', 'asc', 'shc', 'truck', 'vessel'})
        for key, move in moves.items():
            parts = [self.bank[name] for name in move['parts']]
            self.assertEqual(len(move['triggers']), 3)
            self.assertEqual([t['loop'] for t in parts], [False, True, False])
            for track in parts:
                self.assertIn(key, track['equipment'])
