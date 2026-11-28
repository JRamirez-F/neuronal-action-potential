# Model 0.3.4 — Accepted neuronal action potential simulator

**Status:** accepted and frozen, 2026-11-28. User approved revision 4: “It looks very nice to me, shall we consolidate?”

## Frozen release
- Source: Model 0.3.4 ion flux revision 4. The standalone HTML and engine are copied byte for byte, including the original in-app revision label. No functional, numerical or graphical changes have been made during consolidation.
- HTML SHA-256: `1eaa07f36eccb63cf1d03b629e9e20bd5b198cd6d036cc80319d25903ece1005`
- Engine SHA-256: `eed03f84a56c85dcd72250bfd2354f98bb3f7b143095627301d3b685f950a35a` (identical to accepted Model 0.3.3 NKA engine).
- All previous artwork, documentation, tests and test results retained; the original candidate and prior accepted releases are not modified.

## Accepted scope
- Neuronal EDU regular-spiking model; brief and sustained current injection, live solver, playback, fine stepping, spike inspection and scientific dashboard.
- 17 representative membrane proteins: 6 NaV, 4 delayed-rectifier KV, 2 M-type KV, 1 Na leak, 2 K leak, 2 Na/K ATPase. Embedded bilayer, gating morphs and open-state glow.
- 144 schematic background ions; current-directed channel tracers, independent NaV visibility allocation, optional background recruitment, and pump release scaling and reservoir handoff.
- The two K leak icons share unchanged aggregate conductance/current. The two pumps illustrate alternating access and 3 Na:2 K transport with a 40 ms illustrative cycle, offset 20 ms. Released ions disperse over 5 ms of biological time (display parameter).

## Validation record
89/89 prior browser assertions passed in Chromium using page.set_content. All source-manifest entries and the archived HTML were verified before copying; the acceptance does not constitute a new run of those 89 assertions. The historical reports and logs remain immutable records of their respective revisions.

| Test group | Prior passing assertions |
|---|---:|
| `revision4_channel_flux.log` | 17 |
| `revision4_flux_coverage.log` | 7 |
| `revision4_glow.log` | 7 |
| `revision4_kv_integration.log` | 17 |
| `revision4_nka.log` | 15 |
| `revision4_pump_release.log` | 12 |
| `revision4_reservoir_links.log` | 14 |
| Total | 89 |

## Scientific boundaries and next work
The numerical model and authoritative current readouts are unchanged. Visual particles are compressed, illustrative tracers, not calibrated molecule counts or physical trajectories. NaV per-opening visibility floors, finite frame rate and reservoir replenishment limit quantitative interpretation. No ion crossings through closed representative gated pores are intended. Pump cycle timing is illustrative, not measured turnover; constant basal pump current and fixed gradients are retained. Background redistribution is not molecular conservation, diffusion or concentration dynamics.

This is the accepted first complete animated neuronal AP development baseline, not yet a public release or a new experimentally validated model. Prior independent experimental validation and direct NEURON comparison remain outstanding; publication checks include licensing/attribution, accessibility and cross-browser/mobile testing. Synaptic integration, cardiac AP and other educational features are separate subsequent milestones. Preserve this frozen release; future changes belong in a new version.

## Reproducibility
Original Python/Playwright test scripts and logs remain in the package. Two comparative tests need earlier builds as sibling directories. Minimal exact reference files for revisions 2 and 3 are provided in `validation_history/reference_builds`. To rerun, copy the entire accepted folder into a disposable working directory and copy those two reference folders alongside it. Run `python test_*.py` individually (each script writes its own results and sometimes screenshots). Tests require Python, Playwright and Chromium at `/usr/bin/chromium` (adjust the executable path in a disposable copy for other operating systems). Do not run in the immutable release directory. On Windows, the standalone HTML can be opened directly in Chrome without Python or a server.
