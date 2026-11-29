# Scientific and technical documentation

**Neuronal Action Potential Simulator — Model 0.3.6**  
Accepted 28 November 2026 · Electrophysiology Virtual Lab

## 1. Scope and model provenance

This educational model describes a regular-spiking cortical neuron as a single electrically uniform compartment. The primary numerical basis is the rat RS model in Pospischil et al. (2008), Fig. 2a and Methods (R01), with kinetics cross-checked against the ModelDB mechanisms (R02). The original RAT parameter profile and the alternative ModelDB sPY template are retained in the source; the web interface uses EDU. EDU changes only the fast-gate voltage shift relative to RAT, before the equivalent leak/pump decomposition. This is not a species-specific fit or a reconstruction of a complete neuron. No cable propagation, synaptic inputs, dynamic concentrations or calcium channels are modeled in this module.

## 2. Membrane equation

Outward ionic current is positive; positive injected current depolarizes. Let `A = πDL × 10⁻⁸` cm² when diameter and length are in µm. The injected current in pA is converted to current density by `I_inj × 10⁻⁶/A`.

```math
C_m\frac{dV}{dt}=\frac{10^{-6}I_{inj}}{A}-I_{Na}-I_{Kd}-I_M-I_L
```

```math
\begin{aligned}
I_{Na}&=\bar g_{Na}m^3h(V-E_{Na}),\\
I_{Kd}&=\bar g_{Kd}n^4(V-E_K),\\
I_M&=\bar g_M p(V-E_K),\\
I_L&=g_L(V-E_L).
\end{aligned}
```

Units: mV, ms, mS/cm², µA/cm², µF/cm². State vector: `(V,m,h,n,p)` (M gate `p` is called `z` in code).

### 2.1 Parameter profile

| Parameter | RAT | EDU | Source / role |
|---|---:|---:|---|
| Diameter / length (µm) | 61.4 / 61.4 | 61.4 / 61.4 | R01 Fig. 2a |
| Specific capacitance (µF/cm²) | 1 | 1 | R01 Methods |
| Na maximal conductance (mS/cm²) | 56 | 56 | R01 |
| Delayed rectifier K maximal conductance (mS/cm²) | 6 | 6 | R01 |
| M maximal conductance (mS/cm²) | 0.075 | 0.075 | R01 |
| Effective leak conductance (mS/cm²) | 0.0205 | 0.0205 | R01 |
| Na reversal (mV) | +50 | +50 | R01 Methods |
| K reversal (mV) | −90 | −90 | R01 Methods |
| Effective leak reversal (mV) | −70.3 | −70.3 | R01 |
| Fast-gate voltage shift V_T (mV) | −56.2 | −66.5 | R01 / educational calibration |
| M time-scale parameter (ms) | 608 | 608 | R01 |
| Temperature (°C) | 36 | 36 | Fixed reference temperature |

Equivalent whole-compartment capacitance: 118.4368 pF. The alternative sPY profile is not the default and its species identity is not inferred from its template name. See `src/engine.mjs` and the [historical registry](docs/registry/MASTER_PARAMETERS.csv) for all profiles and source classifications.

### 2.2 Channel kinetics

Each gate follows `dx/dt = (x_inf − x)/tau_x`. Define `u = V − V_T` and `f(x,k) = x/expm1(x/k)` with limit `k` at zero.

| Gate | Forward rate α | Backward rate β |
|---|---|---|
| m | 0.32 f(13−u,4) | 0.28 f(u−40,5) |
| h | 0.128 exp((17−u)/18) | 4/[1+exp((40−u)/5)] |
| n | 0.032 f(15−u,5) | 0.5 exp((10−u)/40) |

For fast gates, `x_inf = α/(α+β)` and `tau = 1/[(α+β) × 3^((T−36)/10)]`. For the M gate, `p_inf = 1/[1+exp(−(V+35)/10)]` and `tau_p = 608/[2.3^((T−36)/10) × (3.3 exp((V+35)/20)+exp(−(V+35)/20))]` for EDU. At 36 °C the actual maximum M time constant is about 167.35 ms, not 608 ms. Temperature factors are inherited assumptions; temperature extrapolation is not experimentally validated.

NaV ensemble fractions are open `m³h`, available closed `h(1−m³)` and inactivated `1−h`. Delayed rectifier and M conducting fractions are `n⁴` and `p`. They describe independent-gate populations, not single-channel Markov paths. A value of −55 mV is a teaching reference, not an imposed threshold. The operational reference threshold is the last upward dV/dt crossing of 10 mV/ms before the reference peak.

## 3. Resting conductances and pump

The displayed resting transport model is an algebraic representation of the original leak current, not a fitted pump mechanism. With `D = E_Na − E_K`, set passive `a = g_L(E_L−E_K)/D`, `b = g_L−a`. At resting voltage `V_0`, derive constant net outward pump density `P = −[I_Na(V_0)+a(V_0−E_Na)]/[3−(E_Na−V_0)/D]`. Then `g_NaL = a+P/D`, `g_KL = b−P/D`. The identity `I_NaL + I_KL + P = I_L` holds for all voltages with fixed reversal potentials and P. At rest, the Na and K species currents balance independently with pump contributions +3P and −2P.

| Quantity (EDU) | Value |
|---|---:|
| Rest (mV) | −71.8832671 |
| Na leak conductance, pump-inclusive (mS/cm²) | 0.0040663833 |
| K leak conductance, pump-inclusive (mS/cm²) | 0.0164336167 |
| Net basal pump density (µA/cm²) | 0.1654436633 |
| Whole-compartment net pump (pA) | 19.5946158 |
| NaV current at rest (µA/cm²) | −0.0007069069 |
| Kd current at rest (µA/cm²) | +0.0000056414 |
| M current at rest (µA/cm²) | +0.0331582411 |
| Na leak current at rest (µA/cm²) | −0.4956240830 |
| K leak current at rest (µA/cm²) | +0.2977234441 |

This formulation preserves the original voltage dynamics; no activity-dependent pump kinetics or ATP consumption model is implemented. In real neurons a pump-mediated AHP can occur (R03), but in this model the dynamic AHP arises from modeled conductances, not pump recruitment. The separate leak/pump readouts must not be used to predict pump blockade or altered ionic gradients.

## 4. Numerical implementation

The frozen Python reference uses SciPy DOP853 (rtol 10⁻⁹, atol 10⁻¹¹; protocol-specific maximum step). The browser uses classical fourth-order Runge–Kutta with maximum step 0.0025 ms and splits integration at stimulus edges. The original numerical audit compared against 0.00125 ms refinement. Output sample intervals depend on protocol; the module default is 0.005 ms. State starts at a numerically solved resting equilibrium. The numerical recording is calculated on Run, then played or inspected; the animation does not integrate the equations frame by frame. Display time expansion does not change biological time. State interpolation at the cursor is used to derive current readouts. `index.html` embeds the numerical engine and includes an adapted cursor function for applied noise pulses; `src/engine.mjs` is the deterministic standalone reference, not a file loaded by the HTML.

The optional baseline fluctuations are a seeded Ornstein–Uhlenbeck current stimulus, not voltage decoration: target SD 15 pA, correlation time 3 ms, update interval 0.5 ms, seed 20261128. The noise is on by default and not experimentally calibrated. Toggle it off and rerun for deterministic reference comparisons.

## 5. Guided experiments and recommended observations

| Experiment | Reference stimulus | Observation |
|---|---|---|
| Rest | 0 pA | Balance of ionic currents; optional fluctuations |
| Subthreshold | 200 pA, 5 ms | Graded depolarization without spike |
| Single AP | 500 pA, 5 ms | Regenerative upstroke, repolarization and AHP |
| Repetitive firing | 100 pA, 500 ms | Multiple APs and adaptation |
| Refractory periods | 2000 pA, 1 ms conditioning pulse + variable test | State-dependent recovery of excitability |

Brief control: 0–2000 pA, 0.5–50 ms. Sustained control: 0–300 pA, 50–1000 ms. Paired pulse: conditioning onset 10 ms; test onset 11 ms + gap, gap 0–100 ms in 0.25 ms increments; test 0–4000 pA and 0.5–5 ms. The gap is end-to-onset, not peak-to-onset. NaV availability at test onset measures h, not the open fraction. Both pulses are integrated continuously. A failed test of finite strength is not proof of absolute refractoriness.

### Deterministic reference outcomes

| Metric (500 pA / 5 ms reference, pulse starts at 10 ms) | Value |
|---|---:|
| Rest | −71.883 mV |
| Operational threshold | −55.006 mV |
| Peak | +47.991 mV |
| Peak time | 14.35 ms |
| Amplitude from threshold | 102.997 mV |
| Half-width | 0.7125 ms |
| Maximum upstroke | 743.18 mV/ms |
| Maximum downstroke | −134.49 mV/ms |
| Trough | −75.831 mV |
| AHP below rest | 3.947 mV |

Paired-pulse examples (noise disabled, 1 ms test):

| Gap (ms) | Test (pA) | Total detected peaks | NaV availability |
|---:|---:|---:|---:|
| 1.5 | 4000 | 1 | 2.85% |
| 5 | 1600 | 1 | 79.45% |
| 5 | 2000 | 2 | 79.45% |
| 100 | 1600 | 2 | 99.95% |

Recovery of NaV availability does not establish recovery of resting excitability. Persistent M conductance and hyperpolarization affect the current required to fire. The deterministic resting 1 ms threshold is approximately 1.13 nA. Counts are positive local voltage maxima; strong forced depolarizations or overlapping spikes can confound this criterion. See [acceptance record](docs/history/MODEL_0.3.6_ACCEPTANCE.md).

## 6. Molecular visualization

The scene represents 6 NaV, 4 delayed-rectifier Kv, 2 M-type Kv, 1 Na leak, 2 K leak and 2 pump icons. It quantizes continuous population probabilities; small but nonzero open fractions may have no visibly open icon. Aggregate K leak current is shared, not doubled. Particle flow follows signed ionic current; the visible number of particles is compressed, not a calibrated count. The pump icons depict 3 Na⁺ outward and 2 K⁺ inward over a schematic 40 ms cycle (20 ms phase offset), not a molecular turnover estimate. Background reservoir motion and replenishment are illustrative. The scientific dashboard is the quantitative reference. Whole-compartment monovalent flux is derived from current density times area × 10⁻⁹ × N_A/F (ions/ms). Constants: F = 96485.33212 C/mol; N_A = 6.02214076 × 10²³ mol⁻¹ (R06). Artwork credits and license terms are in [ATTRIBUTION.md](ATTRIBUTION.md).

## 7. Verification, limitations and release policy

The historical numerical audits test solver agreement, parameter values, kinetics, waveform, strength-duration response, repetitive firing, resting current balance and finite paired-pulse responses. The 0.3.6 candidate passed 88 Chromium checks (66 inherited and 22 new paired-pulse tests); earlier molecular checks are historical evidence. See [validation](validation/README.md) for exact scope and execution. No independent experimental fitting of the educational profile, direct NEURON runtime parity, physical mobile-device testing, or quantitative validation across neuron types has been performed. Input resistance is protocol-dependent; C_m/g_L is not a measured active membrane time constant. This model is for teaching, not diagnosis or clinical prediction.

Preserve accepted model profiles and executable hashes. New biophysical values, numerical algorithms or visual assumptions should receive a new version with provenance, rationale and regression results. The historical registry and history preserve the original terminology, including superseded candidate notes; this document describes the accepted 0.3.6 behavior. See [references](REFERENCES.md) for the distinction between direct sources and contextual literature.

## Distribution and licensing (release 0.3.7)

This is a licensing-only release of the accepted Model 0.3.6. Current license scope is defined in [LICENSE](LICENSE), [LICENSE-CONTENT.md](LICENSE-CONTENT.md) and [ATTRIBUTION.md](ATTRIBUTION.md). Historical validation and parameter records remain unchanged. Earlier licenses remain valid for material obtained under them.
