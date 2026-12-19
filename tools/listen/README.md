# Astra listening room

[Open the owner-private library](https://astra-terminal-yard.moistjasmine32.chatgpt.site). Select a scene to hear the layers together, then select the playing title to audition its parts. Click a waveform to start from that point. Loop clips repeat until paused or replaced. Click a sound name for its origin, notes and related takes. Hearts and notes live in this browser's local storage and never change a review status.

Choose Waterfront or Operations above the scene cards. Filters include short loops (up to four seconds) and review for replacement (sim use 3/5). Each score has its own column.

## Rebuild

From the repository root with Python 3.10 or later, choose a fresh output directory.

```sh
python tools/listen/build.py /tmp/astra-listen
python -m http.server 8123 --bind 127.0.0.1 --directory /tmp/astra-listen
```

Open http://127.0.0.1:8123/. The build copies the WAVs and creates library.json from starter/bank.json. The page loads only selected audio and renders mixes locally with Web Audio. Edit the categories, scene timing and featured order in build.py. Changes here require a separate private Site deployment. The repository does not publish to the simulator.

## Listening notes for Astra 03

Astra auditioned short source passages, the 38 new edits (excerpts for longer files) and one second either side of each of the ten new loop joins. These are model listening notes. Named human review and validation of equipment events remain pending. The master manifests are unchanged.

- Compare Box loaded and Box empty with the earlier Landing heavy. The shipyard metal attacks shorten the bell-like ring. Quay impact preserves more background machinery.
- The first Chain tension edit emphasised pitched thumps. The revised mix restores the high-frequency clatter of individual links.
- Ice hall and Ice motor are two different ice plant recordings used as reefer substitutes. Both have audible changes in motor pitch. For longer static shots, compare the synthetic Reefer fan.
- The high call in Niehl gull and the prominent splashes in Hobe tide make repetitions easy to recognise. Use these sparingly under quieter beds such as Muggia channel.
- The Bratislava rail recordings retain the rolling background. The telegraph takes have more space between attacks and are better suited to isolated cues.

FFmpeg loudnorm measured the 100 delivered WAVs between −24.06 and −23.95 LUFS integrated, with maximum true peak −2.89 dBTP. This applies to individual clips. Scene levels vary with the mix. For source rights and precise edits see [bank.json](../../starter/bank.json).

## Terminal Twin comparisons

Choose **Compare Twin sounds** or open [landing comparisons](https://astra-terminal-yard.moistjasmine32.chatgpt.site/?role=landingThud). Each role shows the actual mixer states and equipment. Search also understands names like `motorWhine` and `gantrying`. The comparison buttons always include all takes for the role. Other filters narrow the table below.

Use **My pick** to remember one take per role on this device. Changing the WAV invalidates the pick. **Hear my picks together** plays a 16-second busy terminal preview with defaults for undecided roles. **Copy picks and notes** copies JSON for all roles including undecided entries. See the [pack guide](../../packs/terminal-twin/README.md) for the separate human review process.

## Review desk and movement timing

Open **Review desk** to see the number of takes and distinct source recordings per mixer cue. Select a cue to compare. Click one star under **My vote** to save an overall score. **Library** hides overall votes of one or two stars on this device. **1–2★** shows these sounds so you can clear or change a vote to restore them. **Voted** includes all votes. **Not voted** shows the remaining sounds. Counts follow the current search and filters. This affects the table, leaving source files, movement parts, comparison takes and scene mixes intact. Previous two-score reviews remain in exports and do not count as overall votes. Click the selected star again to clear that score. Select the sound name to check a loop join, add notes or choose Keep, Replace or Reject. Use **Filters → My verdict** to revisit decisions. These ratings are separate from Astra's estimates.

Enter your reviewer name and select **Copy reviews**. To transfer between devices paste the JSON in the review desk on the other device and select **Import reviews**. Matching entries are replaced after confirmation. Other entries remain. The importer checks pack version and clip hashes. Picks and favourites remain separate. No account sync or automatic release approval occurs.

Choose **Quiet shifts** for Morning tide, Night shift and Quiet basin. Open a mix via its playing title to adjust individual levels and replay. In **Try a movement**, travel can finish manually or after 3, 8 or 20 seconds. Restarting travel or resuming it starts a new timer.

For browser checks install Python Playwright and Chromium, then run from the repository root.

```sh
python -m pip install playwright
python -m playwright install chromium
python tools/browser_check.py
```

The optional integration check requires Node 24 and a trusted checkout of shipping-container-sims. It runs the actual mixer and positional player with the audition WAVs in a temporary folder. It checks decoded audio, mixer mappings, shot offsets, staggering, duplicate starts, voice limits and mute. It leaves the simulator checkout untouched.

```sh
python tools/browser_check.py --modules ../shipping-container-sims/src/sims/terminal-twin/modules
```
