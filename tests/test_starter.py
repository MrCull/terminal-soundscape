import collections
import hashlib
import json
from pathlib import Path
import unittest
import wave


class StarterTest(unittest.TestCase):
    def test_bank(self):
        root = Path(__file__).resolve().parents[1] / 'starter'
        bank = json.loads((root / 'bank.json').read_text())
        catalogue = (root / 'CATALOGUE.md').read_text()
        player = (root / 'player.html.in').read_text().replace(
            'BANK_DATA', json.dumps(bank).replace('<', r'\u003c'))
        self.assertEqual(player, (root / 'index.html').read_text())
        self.assertEqual(len(bank), len({a['id'] for a in bank}))
        self.assertEqual({a['file'] for a in bank}, {p.name for p in root.glob('*.wav')})
        counts = collections.Counter(a['group'] for a in bank)
        self.assertGreaterEqual(min(counts.values()), 2)
        for a in bank:
            with self.subTest(sample=a['id']):
                path = root / a['file']
                self.assertIn(f"({path.name})", catalogue)
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), a['sha256'])
                self.assertAlmostEqual(a['lufs'], -24, delta=.11)
                self.assertLessEqual(a['true_peak_dbtp'], -2)
                with wave.open(str(path)) as wav:
                    self.assertEqual(wav.getparams()[:3], (1, 2, 32000))
                    self.assertEqual(wav.getnframes()/32000, a['seconds'])
                source = a['source']
                if isinstance(source, dict):
                    self.assertTrue(source['attribution'] and source['license_url'])
                    master = root.parent / source['file']
                    self.assertEqual(hashlib.sha256(master.read_bytes()).hexdigest(), source['sha256'])

    def test_browser_library(self):
        import tempfile
        from tools.listen.build import build

        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder)
            build(dest)
            data = json.loads((dest / 'library.json').read_text())
            tracks = {a['id']: a for a in data['tracks']}
            self.assertEqual(set(data['categories']), {t['category'] for t in tracks.values()})
            self.assertEqual({t['kind'] for t in tracks.values()}, {'Field', 'Synth', 'Hybrid'})
            for track in tracks.values():
                self.assertTrue((dest / track['file']).is_file())
                self.assertEqual(len(track['wave']), 144)
                self.assertEqual(max(track['wave']), 100)
            for _, _, layers in data['scenes']:
                for name, at, gain in layers:
                    self.assertIn(name, tracks)
                    self.assertTrue(0 <= at < 16)
                    self.assertTrue(0 < gain <= 1)
