# CAK Cycle 001 — exploratory source intake

Status: partial audiovisual correspondence; not qualified. Source video hash in OII-KDF-CAK.md. Extracted mono WAV: 22050 Hz, 1160704 samples; SHA-256 9d3841a4253e21721ae0d363042202252d2ceee7f682cdd7c18ef0416a67491f. Extraction command from prior pass not independently recorded; replay must verify extraction.

Method: scipy.signal.stft, one-second windows (22050 samples), 50% overlap, default Hann window and padding. For each window center in 10–36 seconds, choose maximum magnitude bin within 100–1600 Hz; match candidate labels within ±2 Hz. Exploratory candidates from prior visual review, not frozen predictions.

| Candidate Hz | Peak Hz | Window centers s |
|---|---|---|
|253|253|16.5|
|276|276|14,14.5,15,21.5,22|
|365|363|13.5|
|379|379|17,17.5|
|447|449|18.5,19,19.5|
|447|446|32.5|
|447|447|33,33.5,35,35.5|

No dominant-bin match for 138,388,473,1435 Hz in this pass. This does not establish absence. Temporal alignment to on-screen labels not independently validated. No inference of ancient acoustic intent or physical derivation. Next: full timestamped label transcription, harmonic-aware peak tracking, frozen null model, source-method verification and independent replay. Raw third-party media withheld pending rights review.
