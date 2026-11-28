# Model 0.3.6 — Paired-pulse candidate

Date: 2026-11-28. Separate development copy from the accepted 0.3.5. The standalone numerical engine, embedded ionic model and solver, and molecular animation functions remain byte-identical. No imposed refractory timer, artificial threshold or forced spike.

## Protocol
- Fifth guided experiment: refractory periods. Third injection mode: paired pulses. Fixed conditioning pulse 2,000 pA, 1 ms, onset 10 ms. Second pulse begins at 11 ms + gap. Gap is measured from the END of the first stimulus to START of the second (not from AP peak); range 0–100 ms, 0.25 ms increments. Test amplitude 0–4,000 pA in 10 pA increments, duration 0.5–5 ms in 0.5 ms increments. Default gap 10 ms, second pulse 2,000 pA / 1 ms. Record until 65 ms after second pulse ends. Existing noise checkbox remains as selected (on by default); turn off and rerun for deterministic comparison. Both stimuli solved in one continuous recording. Existing playback speed retained, pulses shaded separately, recorded parameters retained when edits pending, and NaV availability (h, fraction not inactivated) at second-pulse onset displayed as a recording summary. This is not the open fraction or a direct threshold measure.
- Existing peak detector counts positive local voltage maxima; counts are not proof of absolute refractoriness. Very short gaps can overlap the first spike and modify its waveform. Longer/stronger pulses can generate multiple spikes. No recovery curve or systematic threshold search yet. The 0–100 ms gap is provisional; longer recovery may be needed to reach resting excitability, including M-current recovery. No experimental calibration of these new UI settings is claimed.

## Deterministic examples (noise disabled, 1 ms test)
| Gap (ms) | Test amplitude (pA) | Total detected peaks | NaV availability at test onset |
|---:|---:|---:|---:|
|1.5|4000|1|2.85%|
|5|1600|1|79.45%|
|5|2000|2|79.45%|
|100|1600|2|99.95%|

These examples illustrate early failure and relative recovery; do not equate a single failed finite stimulus with absolute refractoriness. NaV availability alone does not establish full excitability recovery.

## Verification
88 Chromium checks passed: 22 new paired-pulse checks and all 66 inherited final-interface checks, including original guided outcomes 0,0,1,13 with noise, EN/ES, playback, recording preservation, viewport widths 320–1600 and pending settings. The earlier 89 molecular regression tests are retained historical evidence and were not rerun for this candidate. No physical mobile or additional browser tests. Test `python test_paired_pulse.py` plus `test_educational_revision3.py`, `test_bilingual.py`, `test_final_ui.py` (Playwright and Chromium). Results and logs included. Prior screenshots are historical; paired_pulse_en/es/mobile.png are current. Candidate awaits user assessment.
