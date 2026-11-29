# Neuronal Action Potential Simulator

**Electrophysiology Virtual Lab · Release 0.3.7 · Model 0.3.6**

An interactive, browser-based laboratory for exploring neuronal excitability and the ionic mechanisms of action potential generation. Designed for teaching physiology in the health and life sciences, it combines a conductance-based neuronal model with synchronized electrophysiological recordings and animated membrane transport.

**[Launch the simulator](https://jramirez-f.github.io/neuronal-action-potential/)** (GitHub Pages must first be enabled by the repository owner.)

![Neuronal action potential simulator — paired-pulse experiment](docs/images/simulator.png)

## Explore

- Resting membrane potential, subthreshold responses, single action potentials and repetitive firing.
- Current injection with adjustable amplitude and duration; paired-pulse experiments to investigate refractory behavior.
- Progressive acquisition, complete-recording review, biological-time control and action-potential inspection.
- Animated voltage-gated Na⁺ and K⁺ channels, passive leaks and Na⁺/K⁺-ATPase; synchronized numerical current and conductance readouts.
- Optional, reproducible baseline fluctuations. English and Spanish interfaces.

## Scientific basis

The simulator uses a single-compartment, Hodgkin–Huxley-type regular-spiking model derived from [Pospischil et al. (2008)](https://doi.org/10.1007/s00422-008-0263-8) and cross-checked against [ModelDB 123623](https://modeldb.science/123623). The educational profile changes the fast-gate voltage shift from −56.2 to −66.5 mV. An equivalent decomposition of the leak current into Na⁺ and K⁺ pathways plus a constant basal pump supports the visualization without changing the underlying voltage equation. These are documented educational choices, not new experimental fits.

The browser solves the differential equations locally. Spikes, adaptation and refractory behavior emerge from channel kinetics rather than imposed voltage thresholds or refractory timers. Molecular graphics depict representative populations, not individual simulated proteins or calibrated ion counts.

## Getting started

Open `index.html` in a modern browser (Chrome or Edge recommended), or use the launch link above after deployment. No server, installation, external libraries or network connection is needed for simulation. Choose a guided experiment or set your own stimulus, then run and inspect the recording. Disable baseline fluctuations and rerun for deterministic comparisons.

## Documentation and reproducibility

| Resource | Contents |
| --- | --- |
| [Documentation](documentation.md) | Model equations, parameter provenance, numerical methods, experiments and limitations |
| [References](REFERENCES.md) | Publications and source material, classified by their contribution |
| [Validation](validation/README.md) | Archived results and instructions for rerunning Python, JavaScript and browser checks |
| [Parameter registry](docs/registry/MASTER_PARAMETERS.csv) | Historical Model 0.2 parameter and protocol inventory |
| [Development history](docs/history/DEVELOPMENT_HISTORY.md) | Consolidated technical record through 0.3.6 |
| [Changelog](CHANGELOG.md) | Major changes and release history |
| [Citation metadata](CITATION.cff) | Suggested software citation |
| [Attribution and licensing](ATTRIBUTION.md) | Artwork credits and license scope |

## Validation status

The deterministic engine passed a 63-check cross-language numerical audit in the development series, including five Python reference recordings. Model 0.3.6 passed 88 Chromium interface checks at its final candidate stage, and all 88 passed again during repository preparation. These are numerical and interface checks, not independent experimental validation. See the validation record for scope and provenance.

## Project

Jorge Ramírez-Franco · Department of Physiology, Universidad Complutense de Madrid (UCM), Spain.

Part of the Electrophysiology Virtual Lab. Feedback and reproducible issue reports are welcome through the repository's Issues page.

## License

- Original software: [PolyForm Noncommercial 1.0.0](LICENSE).
- Original documentation and independently authored original illustrations: [CC BY-NC-SA 4.0](LICENSE-CONTENT.md).
- The original BioDraws illustrations and all derivatives (including NaV/Kv artwork and their embedded counterparts) remain CC BY-SA 4.0. This exception also applies to those components when reproduced in screenshots. No NonCommercial restriction is imposed on those components.

See [ATTRIBUTION.md](ATTRIBUTION.md) for credits and scope. The software is source-available, not OSI open-source. Commercial uses outside the permitted purposes require separate permission. PolyForm expressly permits use by the organizations listed in its terms, including educational institutions and public research organizations.

Prior release v0.3.6 remains available under its original MIT software/documentation and CC BY-SA 4.0 artwork terms. This change does not revoke earlier grants, including for unchanged material obtained under those terms. Historical records and tags are retained as originally published.

This is a licensing-only release; the numerical model remains 0.3.6.

