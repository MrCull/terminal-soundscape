# Terminal Twin audition pack

[Compare takes online](https://astra-terminal-yard.moistjasmine32.chatgpt.site/?role=gantryAlarm). Choose a mixer sound, play A and B, select a favourite and try the busy terminal mix. Browser picks stay local. Copy picks and notes to share them with a maintainer.

## Build

Run from the repository root with Python 3.10+ into a new directory.

```sh
python tools/twin.py build/twin
```

The output includes eight WAVs under `sounds/`, a runtime manifest with SHA-256 hashes, credits by filename and a coverage report listing alternatives, outstanding recording needs and human approval status. Retain the credits with any distribution. The CI artifact is for audition only.

The [source manifest](manifest.json) follows [soundMixer.ts](https://github.com/MrCull/shipping-container-sims/blob/main/src/sims/terminal-twin/modules/soundMixer.ts) and [positionalSound.ts](https://github.com/MrCull/shipping-container-sims/blob/main/src/sims/terminal-twin/modules/positionalSound.ts). The mixer Git blob ID records the checked revision. For each profile every listed machine uses every listed state. The first choice is the default. Files match the names in `src/sims/terminal-twin/assets/sounds/`. No simulator checkout or automatic installation is required. Recheck both files and update the contract test when the simulator changes.

## Review before release

1. Check source rights, attribution, edits and equipment fit. Listen to each one-shot at its trigger. Listen across several loop joins and start from different offsets. Compare at matched levels and in the mix.
2. In a simulator test branch, check long waits, repeated lifts, reversing trucks, overlapping cranes, distant cameras, pause, reset and seek. Check for doubled impacts, stuck voices and clipping. The browser mix approximates a busy scene and does not model distance, the voice cap or simulation time.
3. Put the selected ID first in the profile's choices. Record an actual human decision in [reviews.json](reviews.json), keyed by mixer sound. Each value needs `id`, the WAV's `sha256` from [bank.json](../../starter/bank.json), `reviewer`, listening `notes`, `approved: true` and, for loops, `loopChecked: true`. Ratings and browser picks never grant approval. These decisions cover the specific edits only. Master recordings retain their own review process.
4. Increment the pack version for changed selections. Run `python tools/twin.py build/release --release`. A missing or stale decision blocks release.

Run `PYTHONPATH=src python -m unittest discover -s tests` and `python tools/check_audio.py` (NumPy and FFmpeg required). The latter measures integrated loudness, true peak and the sample step across each loop wrap. It cannot detect distracting repetition or confirm the source event.

## Review queue

Run `python tools/review.py queue.json` for the current replacement queue, source counts per cue and overlapping excerpts. The overlap check flags excerpts sharing at least 80% of the shorter source range. Some are deliberate layers or edits of the same passage. Durations for derivatives without an explicit source length are estimates. This is a sourcing aid, not acoustic fingerprinting.

To include feedback pasted from the listening room, save the Review desk JSON as a local file and add `--feedback my-reviews.json`. Use a fresh output path. The validator rejects stale clip hashes or a different pack version. Keep private reviewer data out of public commits. A listener's Keep verdict never updates the separate release gate.
