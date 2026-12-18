# Astra 08 • Terminal Twin audition drafts

[Play online](https://astra-terminal-yard.moistjasmine32.chatgpt.site) (owner access) or see the [offline mixer](index.html) and [full catalogue](CATALOGUE.md). Open index.html locally with the WAVs beside it. Start with Dortmund yard at low volume, layer Reach stacker, then trigger Quay hiss, Landing heavy and Pin return. Stop all before switching scenes.

The 65 field edits and the recorded layers of 25 hybrids are excerpts from existing CC BY candidates. Their names describe recording contexts. Other equipment or voices may be audible. Keep each recording's attribution, source and licence links and note the edits listed in bank.json when redistributing. The 6 synthetic effects are original procedural sketches, separate from the real recording inventory. Warning sounds are illustrative simulation cues only.

Landing-heavy and Landing-square use separate impacts from the Rauma ship-loading recording. Their names suggest uses by ear. The exact contact and container weights are unknown. These replace the original synth sketches under the same IDs, with new durations and CC BY credits.

All 96 clips target −24 LUFS integrated (±0.1 LU measured by FFmpeg loudnorm), with a −2 dBTP ceiling. The offline desk starts every channel at 28%. Leave extra headroom when layering. All clips are mono 32 kHz 16-bit PCM WAV. Use bank.json for relative paths, durations, loop flags and credits. For precise looping use decoded Web Audio buffers with loop enabled. Fade machinery in and out over 100–250 ms and vary landing selection between moves. Human listening, seam checks and event matching are pending.

To rebuild from the repository root with FFmpeg, Python 3.10+, NumPy and SciPy installed, run `python starter/render.py`. This replaces the generated WAVs, bank.json and index.html. The extension in `yard.py` lists master offsets, filters, transient designs and variable-speed motor layers. Edit player.html.in for offline mixer changes. The [listening room](../tools/listen/README.md) has separate web controls.

## Finding a sound or sequencing a move

In [bank.json](bank.json), match `equipment` and `events` as arrays, then rank by `ratings.usefulness` and `ratings.realism`. Both are editorial estimates by Astra. A 1 means a weak fit, 3 means a plausible stand-in and 5 means especially convincing for the role or especially useful for triggering. These are separate from human review. Equipment tags include receivers of container impacts. For the recorded subject and licence use `source`. For example, find loaded shuttle travel with

```sh
jq '.[] | select((.equipment | index("shc")) and (.events | index("carry")) and .loop) | {file, ratings}' starter/bank.json
```

[Moves](moves.json) maps Terminal Twin's five entity kinds to ordered clip IDs and suggested triggers. Preload all three WAVs per kind. Play the first once, loop the second while the corresponding activity continues and fade it out over 70–100 ms when starting the final one-shot. For precise landing sync, the ASC and SHC putdown clips include 1.22 s of deceleration before contact. STS uses Hoist-take-up, STS-carry and Landing-heavy. Trigger Landing-heavy at contact. For unpredictable timing use an isolated landing at contact instead. Cancel voices on seek or reset and suppress travel during waits. A truck receives a box while stationary, so trigger the ASC handling sounds separately.

Checked against MrCull/shipping-container-sims GLOSSARY.md and src/sims/terminal-twin/{worker/protocol.ts,engine/state.ts,modules/sceneModel.ts}. Follow displayed time and load custody when integrating. Status alone can cover multiple motions. The equipment hints are suggestions for integration. The simulator code is unchanged.

The 13 hybrids in motion.py reuse credited field textures. The shuttle uses a reach stacker proxy, the ASC uses freight rail and the vessel uses ferry audio. Dedicated isolated recordings of those machines and STS boom motion remain desirable. Use equipment.py for labels, applicability and scores. The online player exposes these fields together in library.json.


## Waterfront mixes and review

The online Waterfront previews use 16 seconds to demonstrate each combination. Start Terminal Twin with Muggia-ripples and Gull-single for the sheltered basin. Mix Trieste-lapping with Yard-distant and Gull-answer at the working quay. For exposed water use Hobe-waves, Muggia-channel and Gull-flock. In the sim keep water low, start at a random offset and trigger one gull call every 45–120 seconds at most, about 15 dB below the water. Fade the water down inland. The preview layers and gains are in tools/listen/build.py.

Use the short loops filter for clips up to four seconds. For example, try STS-traverse, Rail-travel, Stacker-roll, Truck-roll and Berth-hum as alternate movement middles. The rail, stacker and ferry recordings are substitutes for ASC, SHC and container ship audio. Workboat-call is a slowed klaxon, so a dedicated large vessel horn is still needed.

Clips must score at least 3 on both scales. A sim use of 3 sets review to `review-for-replacement` in bank.json. These clips are still playable. Other drafts remain pending human audition.
