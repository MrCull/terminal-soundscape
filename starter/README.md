# Astra 03 • Terminal Twin audition drafts

[Play online](https://astra-terminal-yard.moistjasmine32.chatgpt.site) (owner access) or see the [offline mixer](index.html) and [full catalogue](CATALOGUE.md). Open index.html locally with the WAVs beside it. Start with Dortmund yard at low volume, layer Reach stacker, then trigger Air brake, Landing heavy and Twistlock release. Stop all before switching scenes.

The 40 field edits and the recorded layers of 14 hybrids are excerpts from existing CC BY candidates. Their names describe recording contexts. Other equipment or voices may be audible. Keep each recording's attribution, source and licence links and note the edits listed in bank.json when redistributing. The 37 synthetic effects are original procedural sketches, separate from the real recording inventory. Warning sounds are illustrative simulation cues only.

All 91 clips target −24 LUFS integrated (±0.1 LU measured by FFmpeg loudnorm), with a −2 dBTP ceiling. The offline desk starts every channel at 28%. Leave extra headroom when layering. All clips are mono 32 kHz 16-bit PCM WAV. Use bank.json for relative paths, durations, loop flags and credits. For precise looping use decoded Web Audio buffers with loop enabled. Fade machinery in and out over 100–250 ms and vary landing selection between moves. Human listening, seam checks and event matching are pending.

To rebuild from the repository root with FFmpeg, Python 3.10+, NumPy and SciPy installed, run `python starter/render.py`. This replaces the generated WAVs, bank.json and index.html. The extension in `yard.py` lists master offsets, filters, transient designs and variable-speed motor layers. Edit player.html.in for offline mixer changes. The [listening room](../tools/listen/README.md) has separate web controls.
