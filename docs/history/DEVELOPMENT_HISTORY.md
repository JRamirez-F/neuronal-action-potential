# Action Potential Simulator — Model 0.2 final scientific documentation

Status: accepted, 2026-11-26. Step 5: 15/15 automated checks. Step 6: 29/29 automated checks and 11/11 user checkpoints. Historical candidate and pending language below is retained for traceability and superseded by the final acceptance record at the end.

---

# Action Potential Simulator — consolidated scientific documentation through Step 5

Historical records preserved below. MASTER_AUDIT.md supersedes prior interpretations where explicitly noted. Step 5 local automated audit is complete; see final verification for registry acceptance status.


---

## File: README.md

# Action Potential Simulator — Model 0.1 (preliminary)

Python reference implementation, not yet the web application. The original rat regular-spiking parameter set (Pospischil et al. 2008 Fig. 2a, with paper-default reversal potentials) is retained as RAT. EDU changes only VT from -56.2 to -66.5 mV. FERRET is the alternative ModelDB sPY template. The published fit prioritized firing statistics rather than exact spike shape. No NEURON dependency or claim of exact NEURON reproduction. The educational adjustment is not a new experimental fit.

## Run
In Anaconda Prompt, cd to the extracted folder, then:

    python -m pip install numpy scipy matplotlib
    python validation.py

This regenerates diagnostics.png, trace_500pA.csv and results.json. To use the model programmatically:

    from model import EDU, RAT, simulate, features
    r = simulate(EDU, pulses=((10,15,500),), end=65)
    print(features(r))

Pulses use (start ms, stop ms, current pA). Outward ionic current is positive. Input resistance is estimated from a -5 pA, 500 ms step. The passive leak-only time constant is not the measured active membrane time constant. Threshold is measured operationally at dV/dt = 10 mV/ms, not hard-coded as a firing trigger. The feature extractor is intended for the tested moderate current-pulse protocols, not arbitrary current amplitudes or complex stimulus histories. The Na state fractions use independent HH gates, not a fitted Markov state model. Explicit pump currents, separate Na/K leak, concentration changes and compartments are not implemented. The rest root is selected within a hyperpolarized bracket for the supplied profiles. Temperature extrapolation is not validated. Further validation required: experimental waveform comparison, f-I, rheobase, measured membrane time constant, refractoriness, browser solver parity.

## References
- Pospischil et al. (2008), Biological Cybernetics 99:427–441. https://doi.org/10.1007/s00422-008-0263-8
- ModelDB 123623: https://github.com/ModelDBRepository/123623 (sPY_template, HH_traub.mod, IM_cortex.mod)
- Gouwens et al. (2019), Nature Neuroscience 22:1182–1195. https://doi.org/10.1038/s41593-019-0417-0 (future experimental comparison)


---

## File: kinetic_registry.md

# Model 0.1 — supplementary numerical audit

Version: 0.1, unchanged model.py. This supplement inventories hard-coded numbers in the Python implementation; it does not constitute independent verification of each coefficient against the primary paper. Existing `parameters.csv` records the original RAT and calibrated EDU profiles. ModelDB FERRET profile is also in `model.py`.

## References
1. Pospischil et al. (2008), Biological Cybernetics 99:427–441, doi:10.1007/s00422-008-0263-8. Sections 2.2.1–2.2.2; Fig. 2a.
2. ModelDB 123623, https://github.com/ModelDBRepository/123623 (HH_traub.mod, IM_cortex.mod, sPY_template).
3. Gouwens et al. (2019), doi:10.1038/s41593-019-0417-0 (future comparison; not used to fit parameters).

## Fast gating coefficients
All voltages in mV, rates in ms^-1, times in ms. Define u=V-VT and vtrap(x,k)=x/[exp(x/k)-1], with units mV.

| Gate | Forward rate alpha | Backward rate beta | Provenance |
|---|---|---|---|
| m | 0.32 vtrap(13-u,4) | 0.28 vtrap(u-40,5) | Ref. 1, fast gating formulation; Ref. 2 |
| h | 0.128 exp((17-u)/18) | 4/[1+exp((40-u)/5)] | Same |
| n | 0.032 vtrap(15-u,5) | 0.5 exp((10-u)/40) | Same |

Prefactors multiplying vtrap have units ms^-1 mV^-1; other rate prefactors have units ms^-1. Voltage offsets and slopes have units mV. x_inf=alpha/(alpha+beta); tau=1/[q(alpha+beta)]. q=3^((T-36)/10); temperature in degrees C. Q10=3 and reference T=36 C are recorded in parameters.csv. Temperature scaling has not been independently validated in the Python port and has no effect at 36 C.

## M-current coefficients
p_inf=1/[1+exp(-(V+35)/10)] (midpoint -35 mV, slope 10 mV).

tau_p=tau_max/[2.3^((T-36)/10) (3.3 exp((V+35)/20)+exp(-(V+35)/20))]. Voltage shift -35 mV; slope 20 mV; dimensionless coefficient 3.3; Q10=2.3. tau_max=608 ms (RAT and EDU), 1000 ms (FERRET). Source: refs. 1–2; exact temperature extrapolation remains unvalidated.

Conductance powers: Na m^3 h; Kd n^4; M p^1. Ref. 1. Na aggregate open=m^3 h, available closed=h-m^3 h, inactivated=1-h under independent gate assumption.

## Numerical implementation and analysis settings (project choices, not experimental parameters)
- DOP853, rtol 1e-9, atol 1e-11; default max step 0.05 ms, default sampling interval 0.01 ms. Integration split at current pulse boundaries.
- Equilibrium root bracket -100 to -65 mV; vtrap Taylor approximation used for abs(x/k)<1e-6, coefficients 1, -1/2, 1/12. This is a numerical stabilization, not physiology.
- Cylinder lateral area pi*d*L*1e-8 cm^2; pA-to-uA factor 1e-6; capacitance conversion uF to pF 1e6. No endcaps.
- Threshold operational criterion upward dV/dt=10 mV/ms; positive local peaks counted as spikes for tested moderate stimulus protocols; width measured halfway between threshold and peak. Not a fixed voltage trigger.
- Standard test: pulse 10–15 ms, 500 pA, end 65 ms; convergence sample intervals 0.02, 0.01, 0.005 ms, max solver step twice each.
- Passive input resistance: -5 pA from 10 to 510 ms, end 510 ms, sampling 0.1 ms, max step 0.5 ms.
- New recovery test: 500 pA from 10 to 15 ms, end 500 ms, dt 0.02 ms, max step 0.04 ms. No model changes.
- Threshold reference line -55 mV is a teaching choice, not a hard constraint. Additional tests 0/200/300/700 pA for 5 ms and 500 pA for 1 ms.

## Change log
- RAT: published parameter profile kept separately (Fig. 2a plus paper-default reversal potentials).
- EDU: VT -56.2 to -66.5 mV; changes both fast Na and K gating rates. Chosen to obtain a threshold close to -55 mV under the 500 pA/5 ms protocol. Not an experimentally fitted change.
- Recovery diagnostic: extended plot only, no modifications to model or parameter values.

## Known limitations
Single compartment; no explicit Na/K pump or concentration dynamics; leak is lumped; threshold feature extraction limited to moderate pulses; exact reference implementation parity, individual coefficient verification, experimental validation and browser solver parity remain open. M-current contributes to extended AHP. Future adjustments must be separate profiles with change log entries, not overwrites of RAT or EDU 0.1.


---

## File: STEP1_ACCEPTANCE.md

# Model 0.2 — Step 1 acceptance

User local execution confirmed on 2026-11-25. All five user checks accepted. The twelve threshold estimates reproduced the reference console output to displayed precision. Model 0.1 kinetics unchanged.

- Threshold estimates (pA) for durations (ms): 0.25: 4485.72; 0.5: 2246.46; 1: 1127.08; 2: 567.50; 3: 381.23; 5: 232.06; 10: 120.24; 20: 64.58; 50: 31.62; 100: 21.36; 200: 17.21; 500: 16.48.
- Finite 500 ms rheobase estimate: 16.4794921875 pA. Chronaxie estimate: 46.913 ms.
- Refined checks: 1 ms -0.48828125 pA; 5 ms and 500 ms 0 pA.
- Educational direct stimulation: 0–2000 pA, 0.5–50 ms; default 500 pA / 5 ms.
- These are numerical and user-interface acceptance results, not experimental validation.
- Step 1 solver and protocol details: strength_duration_results.json.

Reference model file SHA-256: d571dac229247148a06f53e279a8a51d5f72e75463bb862b65307ed22d426d43


---

## File: STEP2_REVIEW.md

# Model 0.2 — Step 2 review (2026-11-25)

User local execution reproduced the refractory-period outputs and all refined checks (2, 5, 50 ms; differences 0 pA at reported search resolution). Tests 1, 2, 4–7 accepted by user; test 3 marked pending but supported by console output (2 ms threshold 1857.91 pA vs resting 1127.44 pA; 2000 pA evoked second AP). Final visual acceptance remains pending due to user's observation of geometrical waveform.

Supplementary diagnostic: check_waveform.py, using unchanged EDU profile from model.py, DOP853 (rtol 1e-9, atol 1e-11), max step 0.02 ms, output sample 0.005 ms, 22 ms observation. Pulse 1 starts at 2 ms. Compare 500 pA / 5 ms to 2000 pA / 1 ms, plus identical 2000 pA / 1 ms paired pulses at 2 and 5 ms after the first peak. The −55 mV line is a reference, not a fixed threshold. Model provenance: Pospischil et al. 2008 DOI 10.1007/s00422-008-0263-8; EDU kinetic shift −66.5 mV. No changes in conductances or kinetic equations. Half-widths use last sampled upward dV/dt = 10 mV/ms crossing before each peak (not interpolated here) and interpolated half-amplitude crossings.

| Condition | peak (mV) | half-width (ms) | maximum upstroke (mV/ms) |
|---|---:|---:|---:|
| 500 pA / 5 ms, AP1 | 47.991 | 0.712 | 743.2 |
| 2000 pA / 1 ms, AP1 | 47.995 | 0.707 | 743.5 |
| paired 2 ms, AP2 | 46.192 | 0.672 | 656.6 |
| paired 5 ms, AP2 | 47.274 | 0.692 | 711.3 |

Second pulse offset to second AP peak: 5.225 ms (2 ms delay); 2.460 ms (5 ms delay). The near-threshold shoulder is real in the model, not plotting interpolation. Abrupt changes in injected rectangular current produce abrupt changes in dV/dt, not discontinuities of V. Distinguish near-threshold delay from spike duration. The cause of delayed initiation is interpreted in terms of channel recovery and near-threshold current balance, not isolated by intervention. Formal experimental validation is still pending.


---

## File: STEP2_ACCEPTANCE.md

# Model 0.2 — Step 2 acceptance (2026-11-25)

User accepted waveform after supplementary review and requested progression to Step 3. Local run reproduced paired-pulse thresholds and all refined checks (2, 5, 50 ms; 0 pA discrepancy at search resolution). Test 3, initially pending, is numerically confirmed: second AP at 2 ms with 2000 pA, threshold 1857.91 pA versus resting 1127.44 pA. All seven tests accepted computationally; final waveform assessment accepted by user. Original Step 2 review remains the underlying technical record. User asked about AHP near -76 mV; this is emergent, not imposed. Step 3 includes matched-current single-spike AHP comparison and post-train recovery. No changes to model.py or EDU parameters. Experimental validation remains pending.

Reference: Pospischil et al. (2008), doi:10.1007/s00422-008-0263-8. All stimulus delays in Step 2 measured after first AP peak; no second AP detected up to the scan ceiling is protocol-specific, not proof of absolute refractoriness under all conditions.


---

## File: STEP3_REVIEW.md

# Model 0.2 / Step 3 — Review (2026-11-25)

Reference: Pospischil et al. (2008), DOI 10.1007/s00422-008-0263-8, Fig. 2a; accepted educational calibration VT = -66.5 mV. No changes to the model or its parameters.

## Local validation
User accepted execution, repetitive firing, adaptation, frequency-current relation, M-current diagnostic, M-current kinetics and educational controls. User marked AHP/recovery and numerical reproducibility pending. Console outputs match reference AP counts and reported frequencies. Numerical reproducibility is confirmed at the tested resolution: 20, 100, 500 pA yielded 3, 24, 123 APs under both solver settings. Maximum sampled peak timing discrepancy 0.025 ms; late frequency at 500 pA 121.70385395537535 vs 121.58054711246223 Hz (difference 0.12330684291312 Hz). No proof of convergence over all possible protocols is implied.

## Additional recovery diagnostic
Re-executed the existing repetitive_firing.run() with its default protocol: pulse 10–1010 ms, 500 ms post-pulse, DOP853, rtol 1e-9, atol 1e-11, max step 0.5 ms, sample interval 0.05 ms. Values interpolated at specified times after pulse offset. Baseline -71.88326710541816 mV.

| Current (pA) | Minimum post-pulse voltage (mV) | Time of minimum after offset (ms) | V at 100 ms | V at 200 ms | V at 500 ms |
|---:|---:|---:|---:|---:|---:|
|20|-72.32400|132.05|-72.22984|-72.18298|-71.88882|
|50|-73.91820|91.30|-73.89724|-72.79567|-71.89753|
|100|-78.53990|41.15|-76.71073|-73.59054|-71.90834|
|300|-80.17341|51.75|-78.42693|-74.33881|-71.92309|
|500|-81.96061|35.55|-78.89928|-74.45844|-71.92504|

All five sampled conditions return within 0.042 mV of baseline by 500 ms. Minimum post-pulse voltage depends on firing history and pulse offset phase; it need not vary monotonically with current. It is not the same metric as the trough after every individual spike. Recovery numerically confirmed; final user assessment of AHP/recovery remains pending.

## Accepted interface presets
Brief: 0–2000 pA, 0.5–50 ms, default 500 pA/5 ms. Sustained: 0–300 pA, 50–1000 ms, default 100 pA/500 ms. For educational playback, long simulations will need a faster viewing mode or an overview; display slowdown does not modify kinetics.

Limitations: high rates at strong sustained currents not experimentally validated; no explicit calcium-dependent AHP. M-current removal is diagnostic only, and alters resting equilibrium as well as adaptation. Experimental validation remains pending. Step 4 not yet started.


---

## File: STEP3_ACCEPTANCE.md

# Step 3 acceptance — 2026-11-25
User accepted final AHP and recovery assessment; all nine checkpoints accepted. Local console reproduced reference spike counts and rates, M-current diagnostic, and refined checks. Maximum spike timing difference 0.025 ms; late frequency at 500 pA 121.703854 vs 121.580547 Hz. Accepted distinction between single-spike AHP and post-train hyperpolarization, which generally increases with intensity but is not strictly monotonic. Brief controls 0–2000 pA, 0.5–50 ms, default 500 pA/5 ms; sustained 0–300 pA, 50–1000 ms, default 100 pA/500 ms. Playback design: balance slow individual spike inspection with faster train overview; no final speed selected. Model.py unchanged. High sustained firing rates and experimental validation remain outstanding limitations. See Step 3 review and JSON for numerical provenance.


---

## File: STEP4_REGISTRY.md

# Step 4 registry — proposed equivalent resting conductance/pump profile
Original model.py and EDU kinetics unchanged. Baseline: Pospischil et al. 2008, doi:10.1007/s00422-008-0263-8, calibrated EDU VT=-66.5 mV. All original parameters and solver settings preserved in existing registry. This is a project-derived algebraic decomposition, NOT a published pump density or experimental fit.

Let D=ENa-EK, a=gL*(EL-EK)/D, b=gL-a. Passive-only decomposition has gNaL=a, gKL=b. At resting V0 let A=-(INav(V0)+a*(V0-ENa)). To additionally balance each species at rest assuming only Na and K, pump net outward current P=A/[3-(ENa-V0)/D]. Compensated gNaL=a+P/D and gKL=b-P/D. Pump Na current +3P and K current -2P; net +P. Total current identity holds at all V and gate states when reversal potentials and P are fixed. Resting species balance is exact to floating point; not enforced away from rest. Numerical values, protocol, code hash, tolerances, tests in resting_conductances_results.json. Acceptance tolerances (project choices) 0.001 mV waveform, 1e-10 uA/cm2 algebraic/resting balance. Train count includes post-pulse peaks unlike Step 3.

Sources: Pospischil et al. above; Gulledge et al. 2013 doi:10.1523/JNEUROSCI.0220-13.2013 (pump-dependent prolonged AHP in real pyramidal neurons; not used to fit P); pump 3:2 stoichiometry https://pmc.ncbi.nlm.nih.gov/articles/PMC6267510/; SI constants https://physics.nist.gov/cuu/Constants/ (F=96485.33212 C/mol rounded; NA=6.02214076e23/mol exact). No ATP dynamics, concentration changes, Cl leak, pump kinetics or pump-mediated adaptation. The decomposition is one possible effective representation; not a unique inference from voltage traces. Do not use for pump-blockade simulations or changed ionic solutions without a separate validated model. Pump animations should transport 3 Na out/2 K in per representative cycle, not show pump turning on during repolarization. The calculated cycle rate refers to the whole equivalent compartment, not single molecules or graphic particles.


---

## File: STEP4_REVIEW.md

# Model 0.2 — Step 4 review (2026-11-25)

## Status
User accepted 8/9 checkpoints: local execution, individual ionic balance, AP morphology and threshold, voltage-dependent currents, resting currents and pump, numerical equivalence, constant basal pump approximation, molecular representation. Leak decomposition was marked pending; the supplied console results establish computational equivalence. Final user confirmation of this checkpoint remains outstanding. No modifications to model.py or accepted voltage-gated kinetics.

## Local numerical results

| Parameter | Value | Units |
|---|---:|---|
| Rest | -71.88326710541816 | mV |
| Passive Na leak conductance | 0.0028846428571428578 | mS/cm² |
| Passive K leak conductance | 0.017615357142857144 | mS/cm² |
| Pump-inclusive Na leak conductance | 0.004066383309298722 | mS/cm² |
| Pump-inclusive K leak conductance | 0.01643361669070128 | mS/cm² |
| Net basal pump density | 0.165443663301821 | µA/cm² |
| Whole-compartment net pump | 19.594615812252915 | pA |
| Nav at rest | -0.000706906865192625 | µA/cm² |
| Delayed-rectifier Kv at rest | 0.000005641435966064654 | µA/cm² |
| M-type Kv at rest | 0.03315824109029875 | µA/cm² |
| Na leak at rest | -0.49562408304027034 | µA/cm² |
| K leak at rest | 0.2977234440773771 | µA/cm² |

Outward positive. Without pump, net Na and K densities were -0.3522966 and +0.3522966 µA/cm². With pump they were 0 and -5.55111512e-17 µA/cm². Algebraic total-current errors: passive 4.440892098500626e-16; pump 8.881784197001252e-16 µA/cm². Maximum voltage discrepancy across local protocols: 2.693e-9 mV (passive train); pump train 4.323e-10 mV. Counts 0, 0, 1, 2, 25 for resting, subthreshold, single AP, paired and train (whole recording). All checks passed: True.

## Interpretation and design decisions

- K leak conductance is approximately 4.04 times Na leak conductance; Na driving force magnitude is 121.8833 mV vs K 18.1167 mV. Na leak current magnitude is thus about 1.66 times K leak current magnitude. Conductance is not current, nor is it directly a permeability ratio.
- Total Na channel influx equals 3P, total K channel efflux equals 2P at rest by construction (P = net outward pump current). This is a consequence of the assumed Na/K-only transport model, not a universal empirical neuronal ratio.
- User accepts constant basal pump for education, shared SVG shape for delayed-rectifier and M-type Kv distinguished by label, and decoupling quantitative current from visual tracer density.
- Pump and leak decomposition is derived, not an experimental fit. Fixed reversal potentials and constant pump; no concentration-dependent kinetics, chloride or other transporters. No pump blockade experiments under this approximation.
- Preserve Step 4 registry and raw JSON as methodological sources. Step 5 remains a primary-source coefficient and provenance audit; external experimental validation remains outstanding.

Local reference copy of model.py SHA-256: `d571dac229247148a06f53e279a8a51d5f72e75463bb862b65307ed22d426d43` (not a hash independently obtained from user's computer).


---

## File: STEP4_ACCEPTANCE.md

# Step 4 acceptance — 2026-11-25
User accepted leak decomposition and constant basal pump after review of conductance vs current; all 9 checkpoints accepted. Local run reported All checks passed: True. Largest local waveform discrepancy 2.693e-9 mV; Na/K resting net balance 0 and -5.55e-17 uA/cm2. Model unchanged. Same Kv SVG family for delayed rectifier and M-current, distinguished by labels; particle density visually scaled independently of quantitative current. Step 3 playback decision: retain slow motion for individual APs and add overview / faster playback for trains; exact speed TBD.


---

## File: REFERENCES.md

# Reference register — 2026-11-25

- R01 Pospischil M, Toledo-Rodriguez M, Monier C, Piwkowska Z, Bal T, Frégnac Y, Markram H, Destexhe A. (2008). Minimal Hodgkin–Huxley type models for different classes of cortical and thalamic neurons. Biological Cybernetics 99:427–441. https://doi.org/10.1007/s00422-008-0263-8. Authors' PDF https://neurocompute.cnrs.fr/wp-content/uploads/Lausanne2008.pdf. Visually verified pp. 428, 429, 433 (PDF indices 1,2,6). Direct numerical source.
- R02 ModelDB 123623, https://modeldb.science/123623 and https://github.com/ModelDBRepository/123623. Files inspected 2026-11-25: [HH_traub.mod](https://raw.githubusercontent.com/ModelDBRepository/123623/master/HH_traub.mod) (lines 64–138, especially 97–119), [IM_cortex.mod](https://raw.githubusercontent.com/ModelDBRepository/123623/master/IM_cortex.mod) (lines 56–93), [sPY_template](https://raw.githubusercontent.com/ModelDBRepository/123623/master/sPY_template) (lines 36–65). Branch master; commit hash not independently pinned. Direct numerical source. Alternative template parameters verified, but species identity not specified in template itself.
- R03 Gulledge AT et al. (2013). A sodium-pump-mediated afterhyperpolarization in pyramidal neurons. J Neurosci 33:13025–13041. https://doi.org/10.1523/JNEUROSCI.0220-13.2013. Pump stoichiometry and activity-dependent AHP context; no fit of our pump density.
- R04 Bucher D, Goaillard JM (2011). Beyond faithful conduction: short-term dynamics, neuromodulation, and long-term regulation of spike propagation in the axon. https://doi.org/10.1016/j.pneurobio.2011.06.001. Context only.
- R05 Gouwens NW et al. (2019). Classification of electrophysiological and morphological neuron types in the mouse visual cortex. Nat Neurosci 22:1182–1195. https://doi.org/10.1038/s41593-019-0417-0. https://celltypes.brain-map.org/. Future experimental benchmark, not used for fitting.
- R06 NIST CODATA/SI constants https://physics.nist.gov/cuu/Constants/ (Faraday and Avogadro; values carried forward from Step 4). 
- Historical attribution via R01/R02, not independently audited: Traub RD, Miles R (1991), Neuronal Networks of the Hippocampus, Cambridge University Press; Yamada WM, Koch C, Adams PR (1989), Multiple channels and calcium dynamics, in Methods in Neuronal Modeling (Koch and Segev), MIT Press, pp 97–134. 


---

## File: MASTER_AUDIT.md

# Action Potential Simulator — scientific audit 0.2 / Step 5
Date: 2026-11-25. Status: audit candidate awaiting final user confirmation. No changes to model.py. This document supersedes previous interpretations where explicitly noted, not the historical records.

## Source and model identity
Frozen model SHA-256 (LF): `d571dac229247148a06f53e279a8a51d5f72e75463bb862b65307ed22d426d43`. All four prior results JSONs record this same hash. Raw vs LF-normalized hashes distinguish Windows newline changes. R01 source page images confirm 1 µF/cm2 and 61.4 µm, not milli-units as incorrectly extracted by text readers. All RAT fitted values in Fig 2a match, with reversal potentials and temperature taken from Methods. sPY profile matches R02 template; call it sPY rather than assuming species. EDU differs from RAT only in VT (-56.2 -> -66.5 mV). This shifts both fast Na and K kinetics and is not an experimental fit. The Step 4 pump profile is a separate algebraic current decomposition, not a new kinetic model.

## Equations and coefficients
Units: mV, ms, mS/cm2, µA/cm2, µF/cm2. Outward ionic current positive; injected positive current depolarizing. State vector V,m,h,n,p (code calls the M gate z). C dV/dt = Iinj*1e-6/area - sum Iion. Currents: gNa*m^3*h*(V-ENa); gKd*n^4*(V-EK); gM*p*(V-EK); gLeak*(V-ELeak). For u=V-VT and f(x,k)=x/expm1(x/k):

| Gate | alpha | beta |
|---|---|---|
| m | 0.32 f(13-u,4) | 0.28 f(u-40,5) |
| h | 0.128 exp((17-u)/18) | 4/(1+exp((40-u)/5)) |
| n | 0.032 f(15-u,5) | 0.5 exp((10-u)/40) |

x_inf=alpha/(alpha+beta); tau=1/[(alpha+beta)*3^((T-36)/10)]. p_inf=1/[1+exp(-(V+35)/10)]; tau_p=tau_max/[2.3^((T-36)/10)*(3.3 exp((V+35)/20)+exp(-(V+35)/20))]. All gates evolve as (x_inf-x)/tau. Q10 values are assumptions from R02, not experimentally established for this cell; fixed 36 C in EDU. At 36 C, actual maximum tau_p is 608/(2 sqrt(3.3)) = 167.346492 ms at V=-35-10 ln(3.3)=-46.939225 mV. Thus tau_max is a scale parameter, not literal maximum tau. Na open=m^3*h, available closed=h*(1-m^3), unavailable=1-h. These are aggregate independent-gate probabilities, not resolved single-channel Markov states. Kd open=n^4, M open=p. Pump decomposition derivation in STEP4_REGISTRY.md; independent balance and identity tested again.

## Differences from NEURON implementation
Python starts at a solved steady resting equilibrium; original mechanisms initialize gates at zero and evolve them. Python uses adaptive DOP853, exact exp/expm1 and a second-order vtrap Taylor expansion, rather than the original mechanism updates at held V, truncated exponent and lookup tables. Algebra at ordinary voltages is equivalent but no NEURON runtime comparison or exact reproduction of original Fig 2a protocols has been carried out. Numerical verification is not experimental validation. Reference mechanism default g values are not the fitted Fig 2a values. R01 fitted firing statistics; paper explicitly notes kinetics were inherited, not fitted to the specific preparations.

## Interpretation corrections
- VT is not the spike threshold; -55 mV reference line is educational, actual threshold depends on state/protocol. dV/dt criterion 10 mV/ms is operational.
- tau_max is not the actual peak tau. C/gl is passive leak time constant, not measured active membrane tau. Rin=341.2 MOhm is a finite -5 pA pulse estimate. Active membrane time constant still needs a protocol and fit; not claimed complete.
- Step 1 rheobase 16.479 pA is a 500 ms first-spike threshold; chronaxie 46.913 ms depends on this estimate. Search resolution and observation window matter.
- Step 2 early refractoriness means no second AP detected in a finite current scan, not proof that no current can elicit one. Baseline thresholds differ slightly by detection and bracket criteria.
- Step 3 counts only spikes during pulse; Step 4 counts full trace, hence 24 versus 25. Spike peak criterion can misclassify forced depolarization in extreme protocols; no general voltage-clamp detector validated. Late frequency over last three ISIs is not necessarily steady-state. High sustained firing is not experimentally validated.
- Step 4 current identity applies with fixed E and basal P; individual species balance only at rest. No Cl, dynamic concentrations, ATP, Ca-mediated AHP or dynamic pump. Pump activity cannot be interpreted as an experimentally measured density. AHP in EDU emerges mainly from modeled K currents; actual neurons may have additional contributors.

## Registry and revision policy
MASTER_PARAMETERS.csv is human-editable registry; JSON is a structured snapshot, not yet runtime configuration. SOURCE_NUMERIC_INVENTORY.csv lists all numeric literals in the actual source scripts, including plot settings and index constants, with original lines; negative signs are retained in source line (AST treats unary minus separately). Named physiological coefficients, key numerical settings, all recorded protocol metadata and accepted UI values are separately classified in master registry. Not every plot literal is a model parameter. For changes create a new profile and record ID, old/new value, unit, source, reason, predicted effect, tests, user decision and date; regenerate hashes and registry. Do not overwrite RAT or EDU. Future Step 6 will consume structured data and establish Python/browser equivalence. No NEURON dependency at present.

## Outstanding before publication
Formal comparisons with experimental AP features and firing curves; active membrane time constant; confirm physiological reference ranges; actual NEURON parity if needed for advanced mode; browser solver convergence; asset/particle scaling; source-code licensing review before public distribution. R02 master branch was inspected but commit not pinned. References beyond R01/R02/R03/R04/R05 are historical/contextual and not all independently read. See REFERENCES.md and prior records. Numerical and educational acceptance is separate from experimental validation.



---

## File: STEP5_REVIEW.md

# Model 0.2 — Step 5 local audit review

Date: 2026-11-26. Status: numerical audit passed; registry acceptance pending user review. Model unchanged.

## User-provided local execution

- Audit version: 0.2-step5.1; Python 3.13.9 (Anaconda), Windows 10, NumPy 2.3.5, SciPy 1.16.3.
- 14 checks passed, zero failures, one optional historical file missing (`resting_conductances_results.json`). `all_checks_passed: true` applies only to executed checks.
- Raw and LF-normalized model SHA-256: `d571dac229247148a06f53e279a8a51d5f72e75463bb862b65307ed22d426d43`.
- Three parameter profiles passed; 2,916 kinetic comparisons, zero maximum steady-state or time-constant discrepancy locally.
- Rest: -71.88326710541816 mV; capacitance 118.43678640327374 pF; maximum absolute resting RHS residual 6.938893903907228e-17 in native state units.
- Reference pulse 500 pA / 5 ms: one AP; threshold -55.00589164964656 mV, peak 47.991460753789774 mV, half-width 0.7124809267699668 ms, trough -75.83073485728143 mV. The audit explicitly checks spike count, threshold, peak and width; other printed features agree with the accepted reference but are not separately asserted by this regression.
- 200 pA / 5 ms and 500 pA / 1 ms: zero APs; 300 pA / 5 ms: one AP. The latter uses 0.02 ms sampling versus 0.01 ms in initial validation; sampled peak is not an exact continuous-time maximum.
- Leak/pump maximum algebra error 8.881784197001252e-16 uA/cm2; resting species residuals [0.0, -5.551115123125783e-17] uA/cm2.
- Steps 1–3 historical output fingerprints match the frozen model. Step 4 reference archive fingerprint was independently checked and matches; the user's local Step 4 JSON was not found by this run. Earlier user-provided Step 4 console reported successful numerical checks. Recover the locally generated JSON if available; distinguish reference outputs from local outputs.

## Registry file integrity review

The delivered MASTER_PARAMETERS.csv and MASTER_PARAMETERS.json contain 168 entries with 168 unique IDs, nonempty source fields, and matching parameter records after normalizing numeric and empty values for CSV serialization. These checks establish cross-format consistency, not independent experimental validity or a runtime configuration system.

## Checkpoint disposition

User accepted checkpoints 1, 3, 7, 8, 9, 10. Computational evidence resolves 2, 4 and 5. Checkpoint 6 (master registry structure and suitability) awaits user acceptance. Optional local Step 4 checksum check is still missing.

Limitations remain: algebraic source transcription, selected regression protocols, no NEURON parity or independent experimental validation; temperature tests are code algebra only. No parameter changes were made. Proceed to Step 6 following user acceptance of the registry; preserve both original RAT and calibrated EDU profiles.


---

## File: STEP5_FINAL_VERIFICATION.md

# Step 5 — Final local scientific audit verification

Date: 2026-11-26. Model 0.2, audit 0.2-step5.1.

## User-reported execution

The user resolved the missing Step 4 historical JSON by reconciling two local project folders and reran `python scientific_audit.py`. All 15 automated checks passed; zero failed or skipped. This record transcribes the user-provided console, not a new execution on their computer.

- Frozen model raw and LF-normalized SHA-256: `d571dac229247148a06f53e279a8a51d5f72e75463bb862b65307ed22d426d43`. The archived model file also matches this checksum.
- All three profiles passed: RAT RS Figure 2a, educational calibration, ModelDB sPY template.
- Independent kinetic comparisons: 2,916; maximum steady-state error 0.0, maximum time constant error 0.0 ms.
- Resting potential -71.88326710541816 mV; capacitance 118.43678640327374 pF.
- Reference AP: threshold -55.00589164964656 mV; peak 47.991460753789774 mV; half-width 0.7124809267699668 ms; trough -75.83073485728143 mV.
- 200 pA / 5 ms and 500 pA / 1 ms: zero APs. 300 pA / 5 ms and reference 500 pA / 5 ms: one AP.
- Leak/pump algebra error 8.881784197001252e-16 µA/cm²; resting species residuals 0.0 and -5.551115123125783e-17 µA/cm².
- All four historical JSON model hashes now match: strength_duration_results.json, refractory_results.json, repetitive_firing_results.json, resting_conductances_results.json.
- `All checks passed: True`.

## Disposition

The local automated audit is complete. The missing-file issue in STEP5_REVIEW.md is superseded by this record. The master registry structural verification (168 unique entries, CSV/JSON consistency) was previously completed; explicit user acceptance of its structure remains a separate design checkpoint. No kinetic parameters or code have changed. Step 6 can begin following registry acceptance.

Limitations: source transcription and selected numerical regressions are verified, not independent experimental validity, NEURON parity, or browser equivalence. Historical hashes verify recorded model identity, not every historical result or script. Parameter registry remains documentation rather than runtime configuration.


---

# Step 6 — Unified animation data interface (0.2-step6.2)
Date: 2026-11-26. Candidate awaiting user validation. Step 5 registry accepted by user's instruction to proceed. The frozen model and Step 4 decomposition are imported, not modified.

## Run
Copy `animation_interface.py` beside `model.py` and `resting_conductances.py`; run `python animation_interface.py`. Dependencies: NumPy, SciPy, Matplotlib. Output is in `animation_data/` alongside the script. It checks the LF-normalized model hash and records the exporter and Step 4 script hashes. Compressed JSON files contain full column arrays; the corresponding `_overview.json` files contain peak events and min/max bins. The example files are offline exports, not a live simulation. Python gzip can open them with `gzip.open(path,'rt')` and `json.load`. No NEURON requirement.

## Schema
All 34 columns have a common strictly increasing `time_ms` axis; each array has the same length. Voltage, stimulus, voltage derivative, four HH gates (m,h,n,p), five aggregate state fractions, five conductances, six current densities, five passive fluxes, pump cycles, two pump species fluxes, two total species fluxes. The units appear in keys; dimensionless gates/probabilities are 0–1. Ionic current and monovalent cation flux outward positive; positive injected current depolarizing. Pump net current outward positive; Na pump flux=3 cycles, K pump flux=-2 cycles. Constant basal approximation. No explicit ATP use or concentration dynamics.

The conversion factor for whole effective compartment is `area_cm2 * 1e-9 * N_A / F` ions/ms per µA/cm². F=96485.33212 C/mol, N_A=6.02214076e23 mol^-1; inherited Step 4/SI registry. Signed net flux is not the number of independent microscopic bidirectional crossings. At rest, computed pump rate ~122300 cycles/ms over entire effective compartment, not per pump or per illustrated membrane patch. No physical channel counts or individual conductances inferred from population conductance densities.

At arbitrary cursor time, interpolate V,m,h,n,p linearly between numerical samples and recompute all derived fields from these interpolated states, rather than interpolating currents or gate fractions independently. Evaluate the actual additive rectangular pulse schedule at the requested time, start inclusive/end exclusive; do not interpolate stimulus across edges. The final sample has right-continuous stimulus semantics. Reverse seeking is read-only, not backward integration. Live stimulation after rewinding will require a new simulation branch (future). Particle random motion is cosmetic, not currently implemented. Future deterministic seeds or replay buffers may be needed to reproduce exact particle positions on rewind.

## Protocols and resolution
| Protocol | Pulses (start, end ms, pA) | End ms | Max sampling ms | Max solver step ms | Expected total peaks |
|---|---|---:|---:|---:|---:|
| Rest | none |30|0.01|0.05|0|
| Subthreshold |10,15,200|80|0.01|0.05|0|
| Single AP |10,15,500|500|0.005|0.05|1|
| Paired |2,3,2000; 5.77,6.77,2000|80|0.005|0.05|2|
| Train |10,1010,100|1510|0.025|0.25|25 (24 during pulse)|
DOP853 adaptive, rtol 1e-9, atol 1e-11 from frozen model. Peak detection positive local maxima; report peak times and optional last upward dV/dt=10 mV/ms crossing not caused by a stimulus discontinuity. This is an operational detector for these tested protocols, not a universal spike classifier. Reference threshold line -55 mV is educational. Overview bins (up to 1200) preserve exact sampled min/max and times; render envelope or chronological points, not averaged voltage. Full-resolution single AP and paired traces are separate from train overview. Train sampling is coarser; selected-spike fine-window export and validation remain to be implemented. 

## Playback and visualization proposals
Base 1000x slowdown for single AP inspection (0.25x, 0.5x, 1x, 2x, 4x relative speeds); overview separate 1x, 10x, 100x slowdowns or immediate full recording. At 60 Hz display refresh, 1000x slowdown advances ~0.0167 biological ms per frame at default; time interpolation is required. Do not slow or rescale ODE kinetics. At overview speed, particle animation may not meaningfully resolve AP phases; pause and focus a selected spike. No hidden discontinuous time compression. Show actual clock and time axis. Separate quantitative flux values from visible representative particles; use signed direction and bounded nonlinear visual rates (mapping to be calibrated with assets), keep pump packet stoichiometry 3:2; do not imply particle counts compare quantitatively across independently scaled channels. Use consistent ion colors; Na blue, K purple, Ca amber and Cl green are prior proposals, final palette TBD. Na three visual states; Kv and M-type same basic geometry, separate labels. Channel population state fractions are independent-gate HH estimates, not molecular Markov populations. 

## Verification and tolerances
29/29 checks passed in reference execution. Five protocols, five grouped checks each, frozen hash, interpolation, exact serialization and deterministic seek. Max algebraic identity error 1.1368683772161603e-13 µA/cm²; maximum probability sum error 1.1102230246251565e-16. At rest, ionic species residuals <=5.551115123125783e-17 µA/cm². Pump signed flux identity roundoff 2.9103830456733704e-11 ions/ms. Single AP initial 0.01 ms sampling failed proposed current interpolation tolerance (2.399875 µA/cm² > 2); reduced to 0.005 ms, compared with independent 0.0025 ms sample recording: max V error 0.0313651 mV, max gate error 0.000221768, max current error 0.606559 µA/cm². Tolerances are engineering decisions, not experimental error bounds. Full exact round-trip checked for single AP; backward seek reproduces numerical state, not particle trajectories. See JSON for all checks. No changes in model.py.

## Parameter provenance and limitations
`model_snapshot.json` is a read-only bridge from actual frozen EDU dataclass, derived leak and pump and recorded kinetic coefficients. Not a runtime config; future port must consume a versioned config and regress against this snapshot. Retain Step 5 MASTER_PARAMETERS.csv/json and references. Step 6 settings are explicitly listed above and in results; newly created numerical tolerances and playback choices are separate from physiological values. References: Pospischil et al. 2008 doi:10.1007/s00422-008-0263-8; ModelDB accession 123623 HH_traub.mod, IM_cortex.mod; Step 4 derived conductance/pump registry; SI constants from Step 4. No new experimental fitting, no browser parity, no physical particle simulation, no dynamic ion concentrations, no synaptic inputs or presynaptic Ca yet. Dense JSON is an audit fixture (roughly 37 MiB compressed), not recommended as the final browser runtime format. Future live engine computes in browser, stores state history and derives view data on demand; overview arrays lightweight. No external source licensing audit or independent experimental validation completed in this step.


---

# Model 0.2 — Step 6 acceptance and scientific milestone closure

Date: 2026-11-26. Status: accepted by user (11/11 checkpoints). Export schema 0.2-step6.2. This record supersedes candidate/pending status in prior historical documents; original records remain unchanged.

## Local verification
User executed `python animation_interface.py` in `[local project directory]` after restoring the Step 4 Python dependency. All 29 checks passed; all 11 user validation checkpoints were explicitly marked OK. The local console output was reviewed in conversation; the archive contains the reference machine-generated JSON, not a copy of the user's local JSON file.

| Protocol | Samples | Total detected AP peaks | Peaks during stimulation |
|---|---:|---:|---:|
| Rest | 3001 | 0 | 0 |
| Subthreshold | 8001 | 0 | 0 |
| Single AP | 100001 | 1 | 1 |
| Paired pulse | 16001 | 2 | 0 |
| Train | 60401 | 25 | 24 |

There are 187405 time points and 34 synchronized columns. The peak count during stimulation uses peak timestamps, not spike initiation. Train includes one additional post-stimulus peak. Overview bins preserve sampled extrema.

- Maximum total-current and dV/dt algebraic error: 1.1368683772161603e-13 (in corresponding units).
- Maximum Na state sum error: 1.1102230246251565e-16.
- Resting species balance error: 5.551115123125783e-17 µA/cm².
- Pump flux identity roundoff: 2.9103830456733704e-11 ions/ms.
- Single AP interpolation vs finer reference: 0.031365078164540705 mV; gate fraction 0.00022176836896148355; current density 0.6065594368352549 µA/cm².
- Exact serialization and deterministic numerical backward seeking passed.
- Frozen model SHA-256: `d571dac229247148a06f53e279a8a51d5f72e75463bb862b65307ed22d426d43`.
- Reference archive source hashes independently rechecked at closure: model.py, resting_conductances.py and animation_interface.py all match reference export metadata.

## User acceptance
1. Local execution: OK
2. Preservation of original AP: OK
3. Recording overview: OK
4. Channel-state fractions: OK
5. Resting fluxes and pump: OK
6. Ionic currents: OK
7. M-current: OK
8. Numerical verification: OK
9. Scientific dashboard: OK
10. Playback architecture: OK
11. Data and parameter organization: OK

## Model 0.3.1 proposed gate (not yet implemented)
Use modular JavaScript with double precision, versioned runtime parameters sourced from the frozen profiles and registry, stable gating rate expressions, initialization at the equilibrium root, additive pulses split at exact edges, and explicit units. Maintain original Python files unchanged. Compare JavaScript results at matched timestamps against Python, not against graphics. Test the three parameter profiles and kinetic singularities, five Step 6 protocols, current identities, signed fluxes and state bounds, AP counts and timing, reference waveform features, strength–duration and refractory thresholds, frequency adaptation, and convergence under step refinement. Test high-resolution windows within trains before relying on them for molecular inspection. Numerical method and acceptance thresholds for browser parity are to be selected and documented in Model 0.3.1. No automatic clipping or waveform smoothing to conceal instability. Separate biological clock and playback clock; graphics consume numerical state. Browser-side performance, memory, source licensing and reproducibility are release considerations.

## Scope and limitations
Numerical verification and user educational acceptance are not independent experimental validation. Direct NEURON parity, independent recordings, dynamic ion concentrations and activity-dependent pump kinetics, fine interpolation across long train spikes, browser solver parity, particle replay, presynaptic and synaptic modes, cardiac modes, and licensing review remain outstanding or deferred. Basal pump remains constant, ions are fixed-gradient net fluxes; displayed particles are representative, and HH gate fractions are aggregate independent-gate estimates. No parameters, original code, or historical records changed at closure.


---

# Model 0.3.1 — JavaScript equivalence audit (candidate)

## Status
63/63 extended audit assertions passed in Node.js v22.16.0 (Linux), including the aggregate test of five complete reference recordings. User acceptance of manual Run behavior received; local numerical audit and formal milestone acceptance pending. No biophysical changes, no UI changes from manual-run preview. Frozen Python SHA-256 (verified against original archive): `d571dac229247148a06f53e279a8a51d5f72e75463bb862b65307ed22d426d43`. JavaScript module SHA-256 `eed03f84a56c85dcd72250bfd2354f98bb3f7b143095627301d3b685f950a35a`; the standalone HTML contains the same engine with module export keywords removed.

## Reproduction
Extract Model 0.2 Final and this package separately. In this directory run `node run_audit.mjs "PATH_TO_Model_0.2_Final/python_reference/animation_data"`. Requires Node.js; no npm dependencies. The runner first regenerates `validation_results.json` from the five gzip recordings and then runs `audit.mjs`, generating `audit_results.json`. `node sampling_check.mjs` is an additional optional sampling diagnostic. `make_kinetic_fixture.py PATH_TO_python_reference` regenerates the independent Python kinetics fixture (requires the frozen model and Python NumPy/SciPy). Historical JSON fixtures copied unchanged from the accepted archive. The audit assumes these frozen inputs; SHA manifest documents package contents. `index.html` remains the exact manual-run preview, not a new UI version.

## Method and numerical limits
- RK4 maximum step 0.0025 ms; refined step 0.00125 ms for five full recordings; pulse boundaries split. Float64. Voltage/current/gate comparison at matching sample times. Full recording tolerances: 0.15 mV, 0.003 gate fraction, 2 µA/cm², 0.15 mV refinement difference, 1e-9 current balance, 1e-12 probability sum and 1e-10 resting species. Observed worst voltage error 0.0015503 mV; worst current error 0.0187267 µA/cm². Five protocols, 187405 samples, 28 spikes total.
- Profiles: RAT, EDU, FERRET numeric fields exactly equal; profile names are descriptive and not compared. Rest state discrepancy <=1.42e-14. Kinetics: 1467 voltage/profile/temperature combinations at 26, 36, 46 °C, including exact removable singularities; four gates and their time constants per combination. Maximum errors 2.22e-16 and 1.14e-13 ms. Temperature tests verify algebra only.
- AP features: eight original model comparison conditions; use identical 0.01 ms sampling and 65 ms recording. Tolerances rest 1e-8 mV, counts exact, peak/threshold/trough 0.02 mV, time 0.02 ms, amplitude 0.04 mV, half-width 0.01 ms, up/downstroke 1 mV/ms. Input resistance and area/capacitance independently checked. Original Python right-endpoint stimulus convention differs if a pulse ends exactly at recording end; voltage unaffected in tested Rin protocol. JS uses half-open pulse intervals.
- Strength-duration: all 12 reference brackets, adding 0.5 pA to each side, 60 ms post-pulse and 0.02 ms sample; criterion sampled upward 0 mV (or V>=0). Chronaxie ±0.05 ms at twice the archived finite-pulse rheobase. This verifies bracket classification, not an independent global bisection or exact threshold estimate. Reference threshold precision should not be overinterpreted. 
- Refractory: all 18 peak-relative delays, conditioning peak and resting 1-ms threshold; original scan at four early delays, reference brackets expanded by 1 pA at remaining delays, 2000 pA test each delay. Criterion distinct upward 0 mV after a trough <=-40 mV with inward Na current exceeding applied density. JS sampled crossing rather than Python event endpoint, so guard band is an engineering choice. The test establishes absence under these protocols only; not absolute refractoriness under arbitrary stimuli.
- Repetitive firing: all 13 amplitudes, identical 0.05 ms grid and pulse window, exact counts, peak timing tolerance 0.051 ms, early frequency 5 Hz, late 3 Hz, post-pulse min 0.03 mV. All sampled peak times actually identical; 846 peaks during pulses (see machine report for counts). Separate gm=0 diagnostic re-equilibrates and yields 47 spikes, zero adaptation; 24 in control, 35.10% adaptation. High-current rates remain experimentally unvalidated.
- Playback: deterministic physiological seek (not particle simulation). Earlier headless Chromium tests retained, not rerun in this numerical audit. Browser display speed independent of computation by architecture. UI performance on target hardware still pending.

## Additional sampling diagnostic
At 100 pA/1000 ms, compare seek interpolation at odd indices of a fine 0.0025 ms recording (RK4 step 0.00125 ms). Existing 0.01 ms sustained grid: worst voltage 0.092617 mV, channel-state fraction 0.000953, current 1.79550 µA/cm². Proposed 0.005 ms grid: 0.031680 mV, 0.000325, 0.598827 µA/cm². The latter brings current error below the reference single-AP 0.607 µA/cm² observed error. These are sampled diagnostics, not universal bounds. Recommend 0.005 ms for detailed spike inspection and test more intensities; no UI or engine sampling defaults changed in this package. Long-train full resolution/memory/performance design remains open.

## Limitations and future work
No independent experimental validation or direct NEURON comparison. Fixed ionic concentrations, derived constant pump, operational AP definitions and effective compartment remain. No global threshold re-search, no full cross-language validation for arbitrary stimuli and no claim about all browser engines. Shared canonical runtime parameter configuration, licensing, particle rendering, and final UI validation pending. Preserve all historical documentation and reference profiles. Model 0.3.2 starts only after user acceptance.


---

# Model 0.3.1 — numerical milestone closure

User's Windows local run (Node.js v26.13.1, reported in the preceding installation/diagnostic exchange) reported `Audit: 63/63 passed; failures: 0`, after correcting the path to the five frozen Python reference recordings. The subsequent request to continue is treated as approval to begin layout work; the previously proposed 10-item formal radio form was not separately submitted. Progressive acquisition and manual Run behavior were explicitly approved earlier.

- All five complete recordings, 187,405 samples and 28 APs reproduced; maximum voltage discrepancy 0.0015502654918311265 mV, gate discrepancy 0.000011044684484207146 (fraction), current discrepancy 0.01872664850225192 µA/cm².
- Three profiles matched; 1,467 voltage/profile/temperature combinations, maximum steady-state error 2.220446049250313e-16 and time constant error 1.1368683772161603e-13 ms.
- All archived threshold brackets, recovery delays, repetitive firing counts and diagnostic M-current removal passed. See `MODEL_0.3.1_AUDIT.md` for protocols and tolerances.
- Python reference SHA-256: d571dac229247148a06f53e279a8a51d5f72e75463bb862b65307ed22d426d43.
- JavaScript engine SHA-256: eed03f84a56c85dcd72250bfd2354f98bb3f7b143095627301d3b685f950a35a.

The 0.005 ms sustained-trace sampling change is still proposed, not adopted in the current layout. No parameter modifications. Numerical equivalence under tested conditions is not independent experimental validation. Preserve the frozen Model 0.2 archive and Model 0.3.1 audit package separately.


---

# Model 0.3.2 — layout candidate 1

## Scope and decisions
Offline standalone HTML derived from the exact 0.3.1 numerical-audit HTML. The embedded engine block and engine module are unchanged. Layout only: left stimulation/playback, right live voltage/time/spike count, molecular viewport, progressive voltage trace, and collapsible full-width scientific dashboard (collapsed by default). Synchronized exact signed current labels under static pathway placeholders; labels rounded to 3 decimals. No actual channel state transitions or particle motion in this version. Six icons do not encode molecular abundance or pore structure. The pump icon is a placeholder, not a pore model. Scientific dashboard retains previous states and traces. New ±0.1 ms inspection controls move the cursor, not integration time. Mobile stacked layout. English-only candidate; bilingual controls later. Initial paused default reference recording and manual Run behavior retained. Same existing brief/sustained sample intervals 0.005/0.01 ms, respectively; finer sustained inspection deferred to a separate sampling/performance change.

## Verification
14/14 headless Chromium checks, including initial paused state, mode changes without new simulation, progressive trace, pause, dashboard opening, AP navigation, synchronized labels, cursor steps both directions, reset, and mobile horizontal overflow at width 390 CSS pixels. Test used Playwright set_content because direct file URL navigation is blocked by this test environment's policy. Standalone file contains no network dependencies; Windows file-open validation is left to user. This is not exhaustive performance or browser compatibility testing. Existing engine remains unchanged; the full 63-test audit is inherited, not rerun for layout. `desktop_preview.png` captures paused AP inspection with dashboard expanded. 

## Illustrator asset contract — proposed, not final
Use SVG, transparent background, common viewBox `0 0 200 280` for proteins; x=100 center, membrane boundaries at y=100 and y=180, extracellular above, intracellular below. These are drawing coordinates, not physical dimensions. Maintain identical anchors and canvas dimensions between conformations. Pore/transport animation attachment positions are proposed at (100,100) and (100,180) and can be adjusted once drawings are reviewed. No text or baked ions; labels and particles will be separate. Keep comparable channel silhouettes, distinguish Kd and M with runtime labels. Export SVG without embedded raster images, filters requiring external assets, or external fonts; stable IDs if moving subparts are necessary. Make a membrane repeat tile 120 × 80 units with matching edges, lipid heads at top and bottom. Colors provisional and follow accepted interface: sodium #55BFFF, potassium #BF91EB, pump #9AC9B7, membrane #718BA1. Use restrained shading, transparent background, preserve color readability at small sizes.

Asset names (neuronal AP mode): `membrane_tile.svg`; `nav_closed.svg`, `nav_open.svg`, `nav_inactivated.svg`; `kv_closed.svg`, `kv_open.svg` (shared geometry for Kd and M); `na_leak.svg`, `k_leak.svg`; `nka.svg` (initial static illustration; conformational states may be added later). Na/K ATPase must not be depicted as a continuously open pore. Future Cav, vesicles, synaptic receptors are not needed for this milestone. All dimensions/colors can be revised before asset integration.

## Next acceptance
Assess hierarchy, trace area, controls, dashboard visibility, mobile layout, and SVG conventions. After acceptance, integrate the first membrane tile and NaV state assets, then expand to the remaining channels and flux animation. Independent experimental validation, licensing review, canonical runtime parameter configuration, and long-recording fine interpolation remain open.


---

# Model 0.3.2 — Layout revision 2

## User assessment
Accepted: main layout, stimulation controls, electrophysiological recording, scientific dashboard and color palette. Pending: molecular population layout, playback fix local acceptance, and Illustrator specification clarification.

## Implemented playback changes
- Slider minimum and maximum follow the active plot window (full recording or fixed selected spike window).
- Seeking pauses playback and stays in the selected spike window; it no longer selects another spike or switches to full view.
- AP navigation in focus mode selects the adjacent spike relative to the selected spike, independent of cursor position.
- A caption indicates the active slider time bounds.
- Numerical engine and initialization prefix match the preceding HTML exactly. No changes to solver, parameters, sampling, or molecular placeholder artwork.

## Verification
19/19 targeted checks passed in headless Chromium using the HTML content loaded directly (local file navigation blocked by the test environment). Includes brief and sustained modes, slider bounds and seeking, AP navigation, reset, stepping, manual Run and no browser exceptions. The full numerical audit is inherited; it was not repeated. User local browser test pending.

## Proposed molecular design (not implemented or accepted)
25 illustrative objects: 10 Nav, 6 delayed rectifier Kv, 3 M-type Kv, 2 Na leak, 2 K leak, 2 Na/K ATPase. These are graphical counts, not physical densities. Fractions are HH population probabilities, not single-channel stochastic trajectories. A discrete display approximates them; the dashboard remains quantitative. Exact counts, spatial organization and visualization of small open fractions will be refined after user feedback.

## Illustrator
Start only with membrane tile and three Nav states. Proposed 200 x 280 px transparent protein artboards with central x=100, upper membrane boundary y=100 and lower boundary y=180. These are common placement guides, not physical dimensions. Keep exact same artboard, registration and scale across conformations; do not include membrane, labels, particles or guides in exported protein SVGs. Membrane is a separate horizontally repeatable asset; tile width to be decided after design.


---

# Model 0.3.3 — NaV assets accepted; population integration candidate

## Acceptance
User accepted all seven asset checkpoints: closed/open/inactivated geometry, coloring and shading, pore opening, inactivation particle and tether, recovery animation. Model 0.3.2 remains accepted. Integration of the accepted assets is a separate candidate awaiting local testing.

## Implementation
Ten fixed representative NaV copies, with distinct SVG IDs and gradients, are embedded in the self-contained HTML. The numerical engine is unchanged from the accepted revision 2 layout. The model states are closed = h(1-m³), open = m³h, inactivated = 1-h. The exact instantaneous fractions remain in the dashboard. At each recording sample, ten integer counts are assigned using largest-remainder apportionment. A fixed spatial permutation distributes inactivated, open, then closed targets. This is illustrative allocation, not a stochastic channel model. It can produce direct transitions between any two target states and is not a microscopic kinetic sequence. Recorded event times are used for deterministic replay and seeking; between sample times the target counts correspond to the last sampled state. Vector shapes, gradients and tether/particle positions interpolate directly between states with cubic smoothstep over at most 0.12 ms of biological time, shortened to avoid overlap with the next event. This duration is a visual parameter, not a kinetic measurement. At faster playback some transitions may be skipped by screen refresh. At the reference peak the target count is 0 closed, 4 open and 6 inactivated. The scene is illustrative, not to scale; the placement and membrane boundaries are provisional. Mobile viewport allows horizontal scrolling. Other pathways remain static placeholders, and there are no particle trajectories yet. Existing sampling (brief 0.005 ms, sustained 0.01 ms) unchanged; fine sustained-spike sampling remains pending.

## Verification
14 targeted checks passed in headless Chromium using HTML injected directly (file URL access is blocked in this environment): ten copies, unique IDs, resting closed states, absence of initial JS errors, mixed population at peak, sampled count agreement (every seventh reference sample), intermediate morph, deterministic backward seek, spike selection, slider retaining spike window, manual run, sustained run, synchronized train states and no final JS errors. The numerical engine source block is unchanged from revision 2. Full scientific audit inherited, not rerun. Local Windows browser testing and performance assessment remain pending.

## Credits
Images are obtained from BioDraws.com. Modified for the Action Potential Simulator, including coloring, conformations, vector deformation and animation. Adapted illustrations licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Original files and accepted derivatives are retained in assets/nav. Source: https://biodraws.com/.


---

# Model 0.3.3 — NaV population integration, revision 2 candidate

## User review
Accepted asset appearance, population changes, deterministic seeking and repetitive firing. Requested fewer visible channels, clearer open-state transitions and clarification of the apparent opening near −37 mV. Other validation remains pending.

## Numerical diagnostic
Frozen EDU engine, 500 pA from 10 to 15 ms, 0.005 ms samples. At t=13.650 ms, V=-54.966 mV, open fraction approximately 0.1065%, INa=-6.260 µA/cm². At t=14.105 ms, V=-37.559295 mV, open fraction=3.736667%; first open target in previous ten-icon largest-remainder allocation. At t=14.350 ms, V=47.991460 mV, open fraction=41.806767%. First six-icon open target at t=14.130 ms, V=-31.667721 mV. Six-icon open target present for 0.625 ms between first and last sampled open targets (ten-icon span 0.780 ms). These are graphical sampling/allocation properties, not activation thresholds or individual channel dwell times. Small but nonzero population open probability occurs even at rest. No additional artificial voltage threshold.

## Changes
Six representative NaV copies instead of ten, with wider spacing and lipid placeholder ticks filling gaps. Same largest-remainder allocation and deterministic fixed ordering, with explicit exact-model fraction readout (rounded for display, scientific notation for very small nonzero values) and warning when no open icon represents nonzero fraction. At reference peak, 3 open and 3 inactivated targets (rounding of ~41.81% and ~57.77%). Target counts are not literal molecular densities. Morph duration now at most 0.05 ms biological time and at most 35% of interval until next target event, so endpoints are visible for a greater proportion of each event. Graphical duration only; no change to biophysical kinetics. Added 2,000× and 4,000× time expansion and ±0.02 ms stepping; existing defaults and ±0.1 ms steps preserved. Under rapid playback some frames can be skipped. Snapshot target counts precede completion of graphical interpolation. Rare openings still not represented as individual open icons; future ensemble flux visualization must avoid drawing ions traversing visually closed pores. Other pathways remain placeholders; no ion particles yet.

## Tests
Headless Chromium via Playwright: six instances, resting population, near-threshold fraction and below-resolution note, peak count, exact backward seek markup, focus retention, slow speed selection, fine stepping, sustained run, no page errors. Embedded engine block compared byte-for-byte against previous candidate, identical; standalone engine copied unchanged. Full previous numerical audit inherited, not rerun. Local visual assessment remains pending.

## Credits
Images are obtained from BioDraws.com. Modified for Action Potential Simulator (coloring, conformations and animation), adapted illustrations licensed CC BY-SA 4.0. https://biodraws.com/ ; https://creativecommons.org/licenses/by-sa/4.0/ .


---

# Model 0.3.3 — NaV integration, revision 2: accepted baseline

## Acceptance — 2026-11-28
The user approved all seven NaV asset checkpoints and all four revision-2 integration checkpoints (number/spacing, conformational transitions, synchronization/early activation, detailed inspection). The user explicitly approved consolidation of the three complementary representations. Earlier accepted integration behaviors remain in scope. This record supersedes pending/candidate status in historical records, which are retained unchanged.

## Accepted visualization principle (apply to future pathways)
1. Conformations: discrete representative population (six NaV copies). Counts are largest-remainder allocations, not channel density or microscopic trajectories.
2. Numerical fraction: continuous model-derived probability (rounded only for display). Rare openings remain visible in the readout even if no icon is open.
3. Flux: future particle visualization must reflect signed instantaneous ionic current, including small currents below icon resolution, without implying transport through a closed illustrated pore. Use a clearly distinguished ensemble-level indication if necessary. Do not equate open probability with flux or invent a voltage threshold.

The third layer is an accepted design principle, not yet implemented. The reference diagnostic at approximately -55 mV gives about 0.1065% open and -6.26 microA/cm² NaV current density. The first fully open target in the six-icon allocation occurs near -31.67 mV; this is not a biological threshold. The 0.05 ms maximum graphical morph duration and 2,000x/4,000x slowdowns are retained. See revision record for details.

## Frozen files and provenance
- index.html SHA-256: `7e2cc0565661e4dc78b1409851efc6c4e7f5236e4fb9fe7aae67a525d0d6a83f`
- engine.mjs SHA-256: `eed03f84a56c85dcd72250bfd2354f98bb3f7b143095627301d3b685f950a35a`
- Both files are byte-identical to the accepted revision-2 files. The engine also matches the previously audited Model 0.3.1 engine. No numerical or graphical code changes during consolidation.
- Historical validation evidence is included. The full numerical audit is inherited (63/63 in user's local run), not rerun for this packaging step. Initial NaV integration tests refer to the older ten-channel candidate, not the six-channel revision.
- BioDraws attribution and CC BY-SA 4.0 remain applicable to the adapted illustrations. Original and derivative artwork retained.

## Next milestone
Delayed-rectifier Kv and M-type Kv asset development; proposed four and two representative copies respectively. Reuse a two-state purple channel geometry with separate labels; use n^4 and p as the respective open fractions, and independent signed currents for future flux. No fast inactivation state in these modeled pathways. The Kv visual design is not yet accepted; work on separate candidate files. Keep numerical engine frozen. Bilayer, leaks, pump, particle animation, sustained fine sampling and independent experimental validation remain pending.


---

# Model 0.3.3 — Kv integration candidate

User accepted the Kv artwork and requested integration and continued use of the three-layer visualization principle. This is a candidate awaiting local assessment, derived from the frozen NaV baseline.

## Implementation
- Six NaV instances and their complete rendering/assignment code retained. Four delayed-rectifier and two M-type representative Kv copies added, using accepted two-state vector geometry.
- Independent open probabilities n^4 and p, respectively; nearest-integer population assignment at recorded samples with fixed ordering. First visible open target requires probability >=12.5% for Kd and >=25% for M, not biological activation thresholds. At intermediate times displayed targets derive from the preceding sample, while numerical probability is interpolated via seek.
- Deterministic continuous path and palette interpolation using the same graphical 0.05 ms maximum duration and shortened transitions as NaV. Counts describe target states, not necessarily fully settled morphs. No single-channel kinetic interpretation.
- The molecular viewport is widened to 1060 graphical units; horizontal scroll below 960 CSS px. Membrane and leak/pump art are still provisional.
- Three-layer principle: representative discrete conformations; continuous calculated probability (formatted numerical readout); signed current-driven ion movement (future). Current labels already display actual model current densities, outward positive. Ensemble flux below icon resolution must not be shown as transport through a visibly closed pore.
- Shared Kv art is illustrative, not a structural model of a specific subtype. Adapted BioDraws.com art remains CC BY-SA 4.0.

## Verification
17/17 targeted Chromium checks passed with HTML loaded via set_content (local file URL blocked by container browser policy). Test evidence in kv_integration_test_results.json. Local user browser validation remains pending.

- No initial JS errors
- Six NaV, four Kd, two M
- Unique SVG IDs
- Rest probabilities and allocations
- NaV threshold readout unchanged
- NaV peak allocation unchanged
- Both Kv fractions and target counts agree through AP
- Delayed rectifier opens during AP
- Intermediate Kv geometry displayed
- Deterministic backward seeking
- Spike window preserved by slider
- Fine step preserved
- Mode selection retains previous recording
- Sustained recording available
- Sustained Kv fractions and target counts agree
- M fraction increases during sustained firing
- No JS errors after interactions

Standalone engine SHA-256: `eed03f84a56c85dcd72250bfd2354f98bb3f7b143095627301d3b685f950a35a` (identical to accepted baseline). Embedded numerical engine section and NaV rendering functions also compared byte-for-byte during build. Historical numerical audit inherited; not rerun.

## Reference observations
500 pA / 5 ms: at 14.8 ms Kd open fraction 49.149%, two of four targets open; M open fraction 14.061%, zero of two targets open. At 15.5 ms M fraction 14.645%. Default sustained 100 pA / 500 ms: at 300 ms M fraction 29.937%, one of two targets open; at 0 ms 2.440%. The displayed target count is a quantized population illustration, not an experimentally calibrated density.


# Model 0.3.3 — NaV + Kv + glow acceptance

User accepted all six Kv integration checkpoints and subsequently approved the wider, softer glow. This baseline is frozen without changes to the approved HTML. The faulty first glow attempt is excluded. The halo uses existing state and morph attributes, and is visible only for fully open representative channels. Its color and dimensions are graphical, not measures of current or channel probability. The three-layer principle remains: discrete conformation, continuous probability and current-driven ionic flux (pending).

Accepted HTML SHA-256: `0beec1a81f95c9013c1a5f5087f5ffc028aa58d04a63639348e268f8ef58cd50`

Standalone engine SHA-256: `eed03f84a56c85dcd72250bfd2354f98bb3f7b143095627301d3b685f950a35a`. Embedded JavaScript is identical to the accepted non-glowing Kv version.


# Model 0.3.3 — bilayer candidate

Derived from the user-approved wider glow baseline. Only SVG membrane markup changes: 38 original lipid pairs replaced by reusable vector symbols with shaded hydrophilic heads and paired, inward-facing tails; upper and lower head centers remain at y=53 and 85. Lipid positions, protein gaps, channel geometry, viewport, glow and all JavaScript are retained. Original artwork for the bilayer, illustrative not to scale; no simulated lipid diffusion or membrane mechanics. Leak/pump remain placeholders and ion particles are pending.

Embedded JavaScript identical to accepted baseline. Engine file SHA-256 `eed03f84a56c85dcd72250bfd2354f98bb3f7b143095627301d3b685f950a35a`. Candidate awaits user graphical approval.

## Verification
All 17 integration checks and all 7 glow checks passed in Chromium (HTML loaded using set_content). No uncaught JavaScript errors. Local file/browser validation remains for the membrane candidate; full numerical audit inherited, not rerun. See regression.log and JSON test evidence.


---

# Model 0.3.3 — Membrane revision 2 (candidate)

User assessment: color palette and overall appearance accepted; geometry, packing and membrane thickness/alignment require revision. Approved direction: smaller, more numerous phospholipids closely surrounding proteins.

## Graphical changes
- 168 illustrative phospholipids (72 upper, 96 lower), replacing 76 (38 pairs).
- Head diameter 7.6 → 5.3 scene units; tail strokes 1.35 → 1.05; individual tail length reduced from 15 to 13.5 scene units from head center.
- Leaflet center spacing 32 → 28 scene units (y=55 and 83); protein positions unchanged.
- Independent leaflet packing uses the projected outer protein-body envelopes across endpoint conformations, rather than reserving the entire protein bounding box. Lipid spacing is static, not a simulation of lipid diffusion. Conservative clearance and illustrative geometry are intentional; not molecular scale.
- Original color stops, channels, glow and numerical readouts retained. No ion particles yet.

## Verification
- JavaScript identical byte-for-byte to accepted Kv glow baseline and first membrane candidate; engine.mjs identical to accepted baseline.
- 17 existing Kv integration checks and 7 glow checks passed in Chromium using HTML content (see regression.log and JSON results). No new numerical audit necessary for this visual-only change; no independent local file-URL validation performed.
- Actual screenshot at reference time 14.8 ms: membrane_detail.png.
- User graphical approval pending; original accepted baseline unchanged.


---

# Model 0.3.3 — Membrane revision 3 (candidate)

User feedback: embed proteins more naturally in the bilayer, allow a limited graphical overlap with translucent contact phospholipids, and avoid changing the functional code.

- Static rear leaflet layer: 179 phospholipids, with small deterministic variations in position, rotation, scale and opacity.
- Static foreground layer: 60 contact phospholipids at protein sides, opacity 0.62; no contact lipids placed across central pore regions.
- Leaflet head center positions changed from y=55/83 to y=54/77, following inspection of the rendered closed/open protein body contours. Tail vertical scaling adjusted to fit the shorter core.
- Approved lipid palette, protein art, positions, state glow and labels preserved.
- This is a 2D depth/overlap convention, not molecular collision simulation or evidence of lipid permeability. Contacts are fixed across channel conformations.
- The JavaScript script blocks match the previous membrane revision and accepted Kv/glow baseline exactly; engine.mjs is unchanged.
- 17 existing integration and 7 glow checks passed in Chromium using HTML content. User visual assessment and local browser validation pending.

## Files
Open index.html directly in a browser. The HTML is standalone. This archive is a revision patch, not a replacement for the earlier full consolidated package. The previous versions remain intact. See regression.log and membrane_geometry.json for test output and static placement choices.


---

# Model 0.3.3 — Membrane revision 3 acceptance

28 November 2026. User feedback: “this is very nice already”. Interpreted as acceptance of the graphical membrane revision 3; no further changes requested. This baseline preserves the exact approved standalone HTML, including all channel geometries, glow, numerical engine and playback logic.

Accepted graphical convention: 179 static rear lipids, 60 translucent contact lipids (opacity 0.62), leaflet centers y=54 and y=77; slight deterministic positional/orientation variations. Overlap is a 2D illustration of embedding, not molecular collision simulation. Lipids are static. The previous membrane tile under assets/membrane is retained as a historical editable asset; current placements are in membrane_geometry.json and current markup in index.html.

Verification at consolidation: archived revision 3 HTML matches the accepted copy byte for byte; complete JavaScript and engine.mjs match accepted Kv/glow baseline. Prior 24 browser checks are retained, not rerun during consolidation. No new numerical validation claimed.

Next milestone: passive Na and K leak pathway artwork. These are effective fixed-conductance pathways in this model, not voltage-gated channels. No activation glow or gating states will be introduced. Future flux follows signed current, not a gating probability. Pump and ion animation remain pending.

HTML SHA-256: c58cac7f4a0ee7a61720f416427b08eee8ae0eddc89f607f3086869bf5ec6a3f


---

Model 0.3.3 leak integration

Changes:
- Replaced simple leak placeholders with accepted passive Na+ and K+ leak SVG artwork.
- Kept pump placeholder unchanged.
- Updated molecular labels and footer notes.
- JavaScript numerical engine unchanged.

Pending user assessment:
1. Overall appearance of passive pathways
2. Size and embedding in membrane
3. Readability of current labels
4. Balance versus other molecular elements


---

# Model 0.3.3 — Passive leak integration, revision 2

**Status:** candidate for user visual approval (28 November 2026).

Starting point: passive leak integration with the accepted membrane revision 3, NaV/Kv conformations and open-state halos. The user approved the passive artwork but requested larger SVGs and labels, increased K leak visual prominence, and a trial of subtle passive animation.

## Visual changes
- Na leak scale 0.43 → 0.48; K leak scale 0.43 → 0.55. Both remain centered on their existing horizontal coordinates and on the bilayer midpoint. K icon is approximately 15% larger than Na icon in linear dimensions, a qualitative cue rather than a proportional molecular-size or conductance scale.
- Leak name labels 11 → 13 SVG units, current readouts 10 → 12. Added rounded fixed conductances, in mS/cm²: Na 0.0041; K 0.0164. Existing current labels use the outward-positive convention (µA/cm²).
- Subtle shimmer of pore-wall highlights follows biological cursor time (six-ms decorative period, opacity 0.13–0.49). Both channels use the same modulation amplitude, with a small phase offset. It freezes on pause and is deterministic when seeking. No independent animation loop, no channel closing, no change in leak conductance. This is not an ion-flux measurement or animation.
- The pump, voltage-gated channel geometries, membrane, open-state glow and existing controls are unchanged.

## Scientific interpretation
The fixed leak conductances in the accepted EDU model are gNa = 0.004066383309298722 and gK = 0.01643361669070128 mS/cm² (approximately fourfold higher K conductance). The resting leak currents are approximately −0.496 and +0.298 µA/cm², respectively. The larger K conductance does not imply a larger absolute resting K leak current: driving force matters. Conductance is not identical to GHK permeability. Future particle transport must use the actual signed currents rather than icon sizes or decorative shimmer. Leak pathways are lumped fixed-conductance abstractions, not single-channel gating models.

## Integrity and verification
The standalone engine is byte-identical to the accepted membrane baseline. The embedded JavaScript is identical after removing exactly one new visual-only helper and its single render call. No numerical parameter or solver change. Chromium tests executed on actual HTML content (set_content): 17 existing Kv integration checks, seven existing glow checks and ten targeted leak revision checks passed (34 total). Results are included as JSON. Tests include leak labels vs model outputs at rest, peak and sustained stimulation, deterministic seeking and pause, relative icon size, and no runtime errors. Local file opening and visual acceptance remain to be checked by the user; no full independent numerical audit rerun.

## Next steps
User assessment of icon sizes, label readability, qualitative K prominence and decorative shimmer. Next molecular component: Na/K ATPase. Quantitative current-driven ionic flux remains pending.


---

# Model 0.3.3 — Passive leak acceptance

User accepted the passive Na/K artwork, relative size and label readability. The decorative shimmer was barely perceptible and was removed in accordance with the subsequent decision to reserve motion for actual flux. Both icons, labels, conductance values and model current readouts are retained. The embedded JS and standalone engine are byte-identical to the accepted membrane baseline. Reran the 17 Kv and 7 glow checks, plus 7 passive acceptance checks: all 31 passed in headless Chromium using HTML content. Previous shimmer-specific results archived, not counted as new tests. No numerical audit rerun. Pump placeholder and absence of ionic particles remain unchanged. Next: independently assess pump SVGs before integration.


---

# Model 0.3.3 — Na⁺/K⁺ ATPase integration candidate

## Baseline and scope
Derived from the accepted passive leak build. The accepted baseline is untouched. Two copies of the user-approved simplified revision 4 artwork replace the old single pump placeholder. Both preserve the angular body, green shading, left three Na⁺ and right two K⁺ display slots, with the hanging domain omitted. This is illustrative artwork, not a structural model: two actual binding sites are shared, and the pump has three physical cation-binding sites. SVG IDs are independently namespaced. The molecular SVG width increases from 1060 to 1135 units, preserving other protein locations and scale. Only pump-region lipids are repacked, with the same translucent contact convention. The archived membrane_geometry.json describes the pre-pump baseline, not this extended region; authoritative new geometry is inline SVG.

## Animation
The accepted standalone frame mapping is sampled at biological time with a chosen illustrative period of 40 ms; the second pump is shifted by half a cycle (20 ms). No independent animation clock or changes to the solver. Pause, seek, reset, focus windows and fine steps use the existing render path. Sequence: internal Na⁺ binding, Na⁺ occlusion/phosphorylation, outward opening, Na⁺ release, K⁺ binding, K⁺ occlusion/dephosphorylation, inward opening, K⁺ release. Each completed graphical cycle shows 3 Na⁺ out and 2 K⁺ in. Gate openings are mutually exclusive. Display slots are not five independent physical sites. ATP chemistry is not animated. The period and phase durations are illustrative, not fitted kinetics. Pump particle counts are stoichiometric symbols, not quantitative flux or individual enzyme turnover rates; the two icons do not establish pump density.

## Numerical model
Original engine.mjs SHA-256: eed03f84a56c85dcd72250bfd2354f98bb3f7b143095627301d3b685f950a35a. Identical to accepted baseline. Original inline JavaScript is recoverable byte-for-byte by removing the new pump renderer and its single invocation; no existing numerical or UI function was changed. Pump net current remains constant (approximately +0.16544 µA/cm²), with model Na⁺ and K⁺ flux contributions +3 and −2 times the net monovalent equivalent. Existing mol5 readout is the aggregate net current, not current per icon. General current-driven channel particles remain pending.

## Tests
24 existing Chromium channel/glow regression checks plus 15 new pump checks passed (39 total). Tests include unique IDs and valid SVG references, 12,001 sampled cycle phases for mutually exclusive access and occupancy, transport direction, deterministic seeking, pause, fine stepping, period, current labels, numerical pump stoichiometry and sustained recordings. Browser used page.set_content; direct local-file opening and user visual assessment remain pending. Previous accepted test records retained; current outputs are kv_integration_test_results.json, glow_test_results.json, nka_test_results.json. Run test_kv_integration.py, test_glow.py and test_nka_integration.py in this directory (requires Playwright and Chromium at /usr/bin/chromium).


---
# Model 0.3.3 — Na⁺/K⁺ ATPase acceptance

2026-11-28: user approved all five pump integration criteria (size/embedding, transitions, binding/release, asynchronous activity, overall appearance). Frozen HTML and engine are exact copies of the approved candidate. Previous 39 browser checks retained as historical evidence; no new tests needed for the exact copy. Two pumps are illustrative, 40 ms period, offset 20 ms, 3:2 stoichiometry, constant numerical pump current.


---
# Model 0.3.4 — Current-driven ion tracers, first candidate

## Scope and baseline
Derived from Model 0.3.3 NKA accepted (all five criteria approved 2026-11-28). Frozen accepted HTML and engine retained separately. Engine.mjs is byte-identical, and the original inline script is recoverable exactly by removing the added visual module, its render call and the checkbox handler. No numerical calibration, equations, stimulation or playback logic changed.

## Molecular panel
SVG viewBox changes from 0 0 1135 174 to 0 -78 1135 320 (84% greater scene height, same width and existing protein transforms). Root-level labels relocated to leave room for tracers. Faint background reservoirs contain 20 Na and 6 K symbols outside and 6 Na and 20 K inside; these counts and gentle deterministic drift are qualitative illustrations, not concentrations, mass conservation or diffusion simulation. Bright tracer overlay and show/hide control are separate from pump icons and background ions.

## Mapping and timing
For each of five channel families, the display emission rate R=1.25 ln(1+abs(I)/0.12) tracers per biological ms, with I in microamperes/cm², is evaluated on the recording sample grid. A shared monotonic compression preserves ordering of rate for eligible families but not quantitative current ratios. Zero current generates no events. Phase accumulator integrates rate only when an eligible representative pore exists; events distributed round-robin among eligible pores. Finite representative counts and brief openings can suppress visible events even when model current is nonzero; current readouts remain authoritative. Fully open intervals follow the existing deterministic conformation timelines; gated tracers fit entirely inside a single open interval. Minimum transit 0.015 ms, maximum 0.55 ms for gated icons; leak tracers use 2.2 ms. These durations and particle speeds are graphical, not kinetic estimates. Prehistory of passive channels assumes the initial resting current so the paused initial view already shows basal flux. Positive monovalent current maps to outward motion and negative to inward motion. Rendering checks current sign and fully open conformation again, so mismatching or closed-pore events are hidden. The numerical pump current, asynchronous 40 ms illustrative cycles and 3:2 stoichiometric particle animation are preserved; pump particles are not on the channel tracer scale. The visual event stream is deterministic for seeking and uses the existing render clock, not a separate timer. No stochastic gating, concentration dynamics, real particle counts, or flux-calibrated pump kinetics are introduced.

## Verification
17 Kv integration, 7 glow, 15 pump and 17 new channel flux browser checks pass (56 total), including current sign and gate eligibility across 100 AP frames, full event interval checks, basal passive flow, M-type events during sustained firing, exact backward seek, pause, checkbox and numerical labels. No uncaught JS errors. Browser tests used Chromium page.set_content rather than navigating to a local file. Reference AP (500 pA, 5 ms) generates 5 NaV and 12 Kd display events; short opening durations mean only some current is represented by visible pore crossings. This is a first visual candidate requiring local playback and aesthetic assessment. Use 1000x–4000x time expansion and fine stepping for fast NaV transients.


# Model 0.3.4 — Ion flux revision 2

## Assessment and scope
User accepted panel height, particle size, passive flux, Kv efflux and overall speed/fluidity. Requested higher background ion density and more visible motion, and visible NaV conduction in all open representative channels. Revision derived from first ion-flux candidate; accepted Model 0.3.3 NKA baseline and initial 0.3.4 candidate remain untouched.

## Background reservoirs
144 symbols instead of 52: each compartment has 72, with 54 Na and 18 K outside, 18 Na and 54 K inside. Three jittered rows in each compartment; opacity 0.50–0.68 versus 0.43; unchanged 3.2-unit symbol radius. Horizontal drift amplitude up to 12 SVG units (previously 3), vertical up to 5 (previously 2); faster deterministic, phase-diverse oscillations tied to biological time. These densities and motions are schematic, not measured concentrations, Brownian diffusion or particle conservation. Panel height and protein geometry preserved.

## NaV allocation
Original shared family-wide accumulator emitted five NaV tracers in the reference AP, all in only three of six representative pores; the shortest fully open interval was 0.0195 ms. Short intervals were missed even though the icons opened. New independent per-pore allocation gives each fully open interval with nonzero current at least one crossing, subdividing intervals at current-sign reversal when required. On each nonzero sign segment, estimate the integral of the existing compressed family rate apportioned by number of fully open icons (midpoint sample-grid quadrature). Number of transits = max(1, ceil(integral)); evenly spaced starts and 20% overlapping transit durations, clipped to the segment end. Opacity floor 0.65 for NaV tracers. This is a pedagogical visibility floor and adaptive tracer velocity, not physical transit time or calibrated current ratios. Tracers are visible only if the representative pore is fully open and their direction matches the actual current. No artificial opening, change to channel kinetics, or independent animation clock. Rare nonzero population currents below representative open-icon resolution remain unrepresented by pore crossings. Very short openings can still fall between frames at fast playback. Pump particles and other channel family event scheduling unchanged.

Reference 500 pA / 5 ms AP: 6/6 NaV icons receive crossings, 9 NaV tracer events (previously 5 across 3/6); 12 Kd events unchanged. All 126 interior samples across six NaV open windows display an appropriate tracer. Sustained-train midpoint coverage and all gated-event span bounds checked. Model engine.mjs identical to accepted pump baseline; original inline code before and after visual module identical to previous candidate. Current labels remain authoritative.

## Verification
63/63 browser assertions passed: 17 Kv, 7 glow, 15 pump, 17 ion-flux (reservoir count assertion updated for new geometry), 7 new coverage/motion tests. Existing test script for initial reservoir count retained under validation_history. All tests use Chromium set_content; local file navigation and user visual assessment remain pending. See JSON test results. No uncaught runtime errors in tested scenarios.


---

# Model 0.3.4 — Ion flux revision 3

## Scope
Revision 2 graphical assessment accepted; new candidate adds a second representative K leak and optional background recruitment. Previous revision preserved.

## K leak
Two identical purple representative icons at x=960 and 1025. Pumps shifted +65 SVG units; panel width 1135→1200, min CSS width 1028→1087, height 320 unchanged. Local lipid packing replicated; background anchors spread over wider panel. Shared family emission accumulator, round-robin between K leak lanes including rest prehistory. Total gK 0.01643361669070128 mS/cm² and total signed current unchanged; labels aggregate. Icon count is not molecular density. Exact family-wide crossing start/end/sign schedules match revision 2 in reference recording.

## Optional reservoir recruitment
Enabled by default; independent Recruit background ions checkbox. For each existing crossing, select nearest unused same-species background symbol on correct source side, within 110 SVG units for gated or 150 for passive. Reserve for approach (1.2 ms), crossing, dispersal (1.15 ms gated, 0.8 passive) and replenishment (0.9/0.5 ms). Approach ends at unchanged crossing entrance; source hidden during crossing; tracer rendered at full opacity for linked event; source symbol reappears at exit and disperses before fading, then reappears gradually in original reservoir. Deterministic biological time; no independent clock. No additional crossing events. Conservative sign-stability check excludes sign reversals from links. Unlinked crossing keeps original rendering. No physical diffusion, molecular conservation, or concentration dynamics; visual source replacement explicit. Pump animation unchanged.

Reference 500 pA / 5 ms recording: NaV 9/9, Kd 12/12, Na leak 147/168, K leak 119/119 linked; no M events in this reference. Na leak remainder retains original tracer to avoid changing current timing or double-booking symbols.

## Verification
77/77 browser assertions (63 prior + 14 new), Chromium set_content. Original code through numerical and pump modules and engine.mjs unchanged. Existing checks adjusted only for viewport width and disabling optional link mode when testing ordinary drift; prior scripts retained in validation_history. New checks compare crossing schedules with revision 2, verify both K lanes, source selection, nonoverlap, approach/exit continuity, pause/seeking, toggle and sustained recordings. Local browser visual approval pending.


---

# Model 0.3.4 — Ion flux revision 4 (pump release)

## Scope and acceptance
Revision 3's second K leak, background recruitment, trajectories, and overall animation were all accepted in the assessment. The only requested refinement is continued movement and resizing of Na and K after pump release. Revision 3 remains unchanged on disk and in its existing archive.

## Implementation
- Existing pump gate geometry, illustrative 40 ms cycle, 20 ms offset, binding and transport timing, 3 Na:2 K stoichiometry and numerical pump current retained. The original `pumpFrameAt` remains identical; only its rendered ion fade is replaced at the established end of the release trajectory (phases 5.42 and 11.02 of the normalized 12-unit cycle).
- Ten reusable release symbols (three Na and two K for each pump) take over at the exact world-space positions of the bound graphics. Their effective radius grows smoothly from 2.15 to 3.2 SVG units; the bound highlight transitions to the free-ion plus symbol. Each ion moves away from the protein and disperses for 5 biological ms, into extracellular Na or intracellular K as appropriate.
- Choose distinct same-species background destinations near the pump, avoiding any destination booked by a channel recruitment event during the release. Match its moving position, size and opacity at the end and hand off continuously to that existing background marker. A destination symbol is dimmed during the final merge to avoid duplicating particles. If no free local destination exists, the released tracer travels beyond the right edge instead of disappearing in the middle of the visible compartment. This is a graphical reservoir handoff, not conservation of individual molecular identities or quantitative concentration dynamics.
- No changes to channel flux schedules, original background recruitment jobs, membrane geometry, leak conductances, voltage/current functions, solver, or engine.mjs. No additional animation clock. Optional channel recruitment remains independent of pump release.

## Validation
89/89 assertions passed in Chromium via set_content: all 77 previous regression checks and 12 new release checks (see revision4_*.log and pump_release_test_results.json). New assertions cover center/radius handoff, same-compartment trajectories, species and source reservations, exact destination merge, deterministic backward seeking and pause, optional recruitment toggle, sustained stimulation and absence of browser errors.
All complete release trajectories in the default brief recording (15/15) and default sustained recording (250/250) found destinations in the background reservoir. These are illustrative particles, not physical ions or an experimental estimate of turnover. Local browser graphical assessment remains pending. The preview files pump_na_release.png and pump_k_release.png are actual screenshots of the new candidate.


---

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


---

# Model 0.3.5 — Educational interface candidate 1

Status: development candidate; November 28, 2026. User assessment pending. Source: frozen Model 0.3.4 accepted. No numerical model, animation scheduling, protein geometry or transport logic changes. The original inline script and engine.mjs are byte-identical; a separate UI script uses the existing functions.

## Changes
- Four guided experiments load a newly computed recording, paused at t=0: rest (0 pA/5 ms), subthreshold (200 pA/5 ms), single AP (500 pA/5 ms), repetitive firing (100 pA/500 ms). The reference recordings yielded 0, 0, 1, and 13 detected APs, respectively. The guide reports the total detected APs in the completed recording separately from the cursor count.
- First AP inspection enters focus/review at the first measured peak; disabled for no-spike or pending recordings. Manual slider changes retain the previous recording until Run, and the recorded stimulus is explicitly labeled.
- Maximum desktop width increased from 1320 to 1650 CSS pixels. At 1600px viewport the full molecular view fits; at 390px the page fits with local horizontal scrolling of the SVG, with scroll hint and keyboard focus.
- Optional reservoir dimming (25% group opacity, including linked approaches) and SVG numerical label visibility (currents, counts, and leak conductances). Pure CSS: no changes to the schedules or numerical values. Existing tracer/recruitment controls and scientific dashboard retained. Technical interpretation text is folded into expandable details.
- English interface only in this candidate; bilingual interface, full cross-browser/mobile-device assessment and additional educational exercises remain pending.

## Verification
89 inherited assertions and 20 new UI assertions passed in headless Chromium via page.set_content. Test logs: validation_035/*.log and educational_ui.log. Actual local Chrome and other browsers/devices not tested. Earlier source checks and limitations remain applicable. A mobile grid overflow found in testing was fixed before the final successful suite.

HTML SHA-256: `de90311cccc88a4ebdc379cb5c0066309052a4e0d31f5f72412037e545f56507`

Engine SHA-256: `eed03f84a56c85dcd72250bfd2354f98bb3f7b143095627301d3b685f950a35a`

The accepted 0.3.4 source was not changed. See prior acceptance and cumulative scientific documentation for model assumptions, graphical approximations and publication limitations.


---

# Model 0.3.5 — Educational interface revision 2

Date: 2026-11-28. Development candidate, pending user assessment. Built from the first 0.3.5 educational candidate; 0.3.4 remains frozen. User accepted observation prompts, overall layout, visualization controls, direct AP inspection and dashboard access; guided experiments remained pending.

## Changes
- Preserve selected time expansion on guided experiment selection, manual stimulus-mode selection and view changes. Explicit AP inspection and AP navigation still select 1000× for detailed inspection.
- Fixed grid areas for live open-fraction labels and low-opening warnings; no panel-height changes during sampled AP states at six viewport widths (320–1600 px).
- Remove pump heading and hide both live pump phase labels; retain live aggregate pump current, legend, animation, technical interpretation and dashboard.
- Optional seeded Ornstein–Uhlenbeck-like background current input (off by default). Exact discrete OU recurrence, sample-and-hold at 0.5 ms; stationary target current SD 6 pA, correlation time 3 ms, fixed seed 20261128. Added to the commanded stimulus throughout the recording, including rest. Numerical integration reuses original simulate and RK4, and seek reports actual summed current. Stimulus shading remains the commanded pulse. No changes to ionic equations, model parameters, pump, or tracer logic. Noise represents a phenomenological background current, not measured channel noise or validated synaptic noise. Finite traces need not have zero mean. The standalone engine is unchanged. A new noise-on recording must be calculated after toggling the option; same seed yields identical traces.
- Optional baseline voltage zoom (−76 to −66 mV; spikes clipped) is view-only.

## Validation
Original deterministic recording exactly matches previous build; core numerical functions rhs, rk4, simulate, currents, kinetics, rest, derive and observe and engine.mjs unchanged. 20 existing educational UI checks and 21 new targeted checks passed in Chromium. Earlier 89 molecular regression results are archived from the previous candidate, not rerun for this revision. Noise-enabled guided AP counts: 0 rest, 0 subthreshold, 1 single, 13 train. Noisy rest 10–80 ms: mean −72.086 mV, SD 0.267 mV, min −72.629 mV, max −71.659 mV. No uncaught browser errors in these tests. Six viewport widths tested, not physical devices. See JSON results and test scripts. The new noise protocol requires further scientific calibration before any claim of quantitative biological realism.


---

# Model 0.3.5 — Educational revision 3

Status: candidate, 2026-11-28. Derived from educational revision 2; the previous release is untouched.

## Changes
- Hide pump net-current text at the bottom of the molecular SVG and remove Pump from the molecular legend. The numeric DOM element is retained for compatibility, and the scientific dashboard retains the current. Existing phase labels remain hidden.
- Permanently suppress all three dynamic low-opening warnings; remove their reserved rows. The exact population fractions and the general rare-opening caveat in expandable model assumptions remain.
- Enable background current noise by default, increase the illustrative OU target current SD from 6 to 15 pA; retain tau 3 ms, 0.5 ms updates and seed 20261128. This is a change in stimulus protocol, not the ionic equations. Noise toggle marks the recording pending; press Run or select a preset to regenerate.
- Resting guided experiment automatically selects baseline zoom (−76 to −66 mV) and full trace review. Other guided presets restore full voltage scale. Manual zero-current run also selects baseline zoom. Playback speed unchanged when switching presets.

## Validation
22/22 targeted Chromium checks passed (HTML content loaded directly). Rest stats after 10 ms: -73.745 to -71.322 mV, mean -72.389 mV, SD 0.668 mV; zero spikes. Noisy subthreshold/single/repetitive counts: {'sub': 0, 'single': 1, 'train': 13}. Noise off restores flat deterministic rest. Same seed reproduces trace. Panel stable at 320, 390, 800, 1200 and 1600 px. Standalone engine and inline simulate/seek block byte-identical to revision 2. No uncaught browser errors in targeted tests. Older validation results retained as historical records, not rerun; earlier tests assuming noise off by default need adaptation for this new default. Other browser/device validation pending.

The OU amplitude is provisional and not experimentally calibrated. No noise has been added to the displayed voltage independently of the solver. Fixed seed intentionally gives repeatable fluctuations. On full AP axes fluctuations are less apparent than in baseline zoom.


# Model 0.3.5 — Educational revision 3a

2026-11-28. User confirmed guided experiments work and requested the name Baseline fluctuations.

Text-only update: checkbox renamed; technical parameters retained in expandable assumptions; corrected outdated default description. Noise remains enabled by default with target current SD 15 pA, correlation 3 ms, update interval 0.5 ms and unchanged seed. All scripts and engine byte-identical to revision 3. Prior 22 targeted test results retained; no new numerical changes.

All 22 targeted Chromium checks rerun successfully after the wording change; original 89 molecular regression results retained, not rerun.


---

# Model 0.3.5 — Bilingual educational candidate

Status: candidate for user assessment, 2026-11-28. Derived from revision 3a, which remains untouched. English is the default; select Español in the header. Switching languages is a display-only operation: the existing recording, biological time, selected speed, playback and pending settings are preserved. Numeric values and units remain in scientific notation (decimal point); number formatting has not been fully localized.

## Educational review
- Updated prompts in both languages: resting potential and baseline fluctuations, graded subthreshold depolarization, AP activation/inactivation/repolarization/afterhyperpolarization, and M-type K channel activity during frequency adaptation.
- Translated guided experiments, controls, live readouts, dashboard, model assumptions, accessibility labels, and attribution wording. The selected language is session-only, not saved across reloads.
- Retained the approved default baseline fluctuations (15 pA target SD, 3 ms correlation, 0.5 ms update, fixed seed), optional deterministic reference, and existing molecular artwork and trajectories.
- The original ionic equations, RK4, noise protocol, channel and pump animations, and flux scheduling have not been changed. The main script has UI-only translation edits; the standalone engine file remains byte-identical to revision 3a.

## Validation
47 checks passed in Chromium: 22 inherited revision 3 checks and 25 bilingual checks. Both sets were executed on the final candidate. Spanish preset spike counts: rest 0, subthreshold 0, single AP 1, train 13. Language switching preserved recording identity, cursor, playback settings and pending state; running playback continued. Spanish layout had no page overflow and molecular panel height was stable at tested widths of 320, 390, 800, 1200 and 1600 px. No runtime errors. The earlier molecular test suite is retained as historical evidence, not rerun here. Testing used HTML content directly in Chromium rather than physical devices or all browsers. User review of Spanish terminology and final visual presentation remains pending.

Run `python test_bilingual.py` and `python test_educational_revision3.py` with Playwright and Chromium installed (scripts use /usr/bin/chromium). See the associated JSON files. The bilingual screenshots are from this candidate; previous preview images are historical.

Do not consolidate as an accepted 0.3.5 baseline until user approval. No new scientific calibration is claimed.


---

# Model 0.3.5 — Final educational interface candidate

Date: 2026-11-28. The user accepted all five bilingual interface criteria and requested final visual cleanup and a playback control in the scientific dashboard. This revision implements those requests; final visual confirmation is pending.

## Changes
- Removed the live RK4 solver caption from the main interface in both languages. Numerical settings remain documented in the model records.
- Removed the representative counts from the NaV, delayed rectifier KV, M-type KV and K leak SVG headings in English and Spanish. Actual protein counts, dynamic state readouts, accessibility description and model assumptions remain unchanged.
- Removed the schematic/not-to-scale caption from the molecular scene in both languages. Scientific assumptions still describe the schematic nature of the animation.
- Added a native Play/Pause button within the expanded scientific dashboard, sharing the existing main playback handler. The label, accessible name and disabled state track the main button, including language switches, pending settings and end of recording. The button has a minimum 44px height and visible keyboard focus.

## Verification
66 Chromium checks passed: 22 educational revision 3 checks, 25 bilingual checks, and 19 final UI checks. The final checks include keyboard playback, recording identity, synchronization in both directions, automatic end, pending and regenerated states, and mobile layout at 390px. All three suites were run on the final HTML. The standalone numerical engine is byte-identical to the previous candidate, and the numerical/model section of the embedded script is unchanged. The earlier 89 molecular tests remain historical evidence, not rerun for this UI-only revision. No physical-device or additional-browser testing was performed.

Reference outputs: rest 0 APs; subthreshold 0; single AP 1; repetitive firing 13. No change to baseline fluctuations, ionic kinetics or graphical transport schedules.

Run `python test_educational_revision3.py`, `python test_bilingual.py`, and `python test_final_ui.py` with Playwright and Chromium installed. The final dashboard screenshots show the updated interface; earlier screenshots retained for history may show earlier labels.


# Model 0.3.5 — Acceptance record

Accepted 2026-11-28 by the user after final bilingual and visual assessment. The approved index.html and engine.mjs are byte-identical to the final candidate. The 66 final Chromium checks are archived; the 89 earlier molecular tests are historical, not rerun for consolidation. Fixed-seed baseline fluctuations are enabled by default; disabling them restores deterministic dynamics. English defaults; language switching does not reset playback. Numerical solver and illustrative molecular limitations remain documented. No additional browser or physical-device verification at consolidation.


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


---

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
