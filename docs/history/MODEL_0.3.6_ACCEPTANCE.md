# Model 0.3.6 — Acceptance record

Accepted 2026-11-28 following user assessment and discussion of recovery of excitability. The user accepted the existing paired-pulse behavior and explicitly requested no changes or additional features. All six assessment criteria are accepted, including refractory behavior following clarification.

## Frozen implementation
The approved index.html, engine.mjs, model equations, parameters, playback, molecular assets and paired-pulse controls are unchanged. Only archive metadata, acceptance documentation, README and manifest were added or updated. The 0–100 ms gap remains; no recovery curve, extended interval, or additional readouts were implemented. Baseline fluctuations remain optional, enabled by default.

## Physiological interpretation
Recovery of NaV availability is not equivalent to recovery of excitability. In the model, 1 ms test pulses require comparatively high current even at rest (approximately 1.13 nA); the continued elevation of M-type K conductance and slow afterhyperpolarization following the conditioning pulse further raise the threshold. At a 100 ms gap, the documented deterministic example produces a second detected peak with a 1600 pA test pulse despite near-complete NaV recovery. This is internally consistent with the model, not an independently experimentally validated recovery time course. Failure with a finite current does not establish absolute refractoriness. The existing candidate protocol and validation examples are preserved verbatim in the historical record.

## Verification
196 entries in the candidate checksum manifest verified prior to archiving. The archived 88 passed Chromium checks (66 inherited interface + 22 paired-pulse) are retained; not rerun during consolidation. Earlier molecular tests are historical evidence. No changes to the tested executable. No independent experimental validation or physical mobile testing added.

Approved index.html SHA-256: `cf3589e8583d191f5bf554d41e69e992658633e2035f7c9dff1b162536e48924`

Engine SHA-256: `eed03f84a56c85dcd72250bfd2354f98bb3f7b143095627301d3b685f950a35a`
