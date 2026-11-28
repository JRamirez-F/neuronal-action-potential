# Scientific references and provenance

The following entries retain the reference identifiers from the Model 0.2 audit and consolidated history through Model 0.3.6. Citations are classified by actual contribution; contextual papers did not supply fitted parameters. DOI metadata for the four principal papers was rechecked for this repository preparation.

## Direct numerical sources

**R01.** Pospischil, M., Toledo-Rodriguez, M., Monier, C., Piwkowska, Z., Bal, T., Frégnac, Y., Markram, H., & Destexhe, A. (2008). Minimal Hodgkin–Huxley type models for different classes of cortical and thalamic neurons. *Biological Cybernetics, 99*, 427–441. [DOI: 10.1007/s00422-008-0263-8](https://doi.org/10.1007/s00422-008-0263-8). [PubMed](https://pubmed.ncbi.nlm.nih.gov/19011929/). [Authors' article page](https://neurocompute.cnrs.fr/abstracts/lausanne2008/).

Role: regular-spiking parameter profile, geometry, equations and default reversal potentials; Methods §§2.2.1–2.2.2 and Fig. 2a. Original audit checked printed pages 428, 429 and 433. The educational V_T adjustment is our own choice; it is not a value fitted by the authors for this simulator.

**R02.** ModelDB accession 123623. [Model entry](https://modeldb.science/123623) · [Source repository](https://github.com/ModelDBRepository/123623). Reference files inspected in the original audit: `HH_traub.mod`, `IM_cortex.mod` and `sPY_template` on the master branch (25 November 2026). The original audit did not pin an upstream commit.

Role: cross-check of the gating rate equations, temperature factors and alternative sPY profile; no direct NEURON runtime equivalence claimed. The project contains its own Python and JavaScript implementation, not a copy of the upstream MOD files.

## Physiological context and future benchmarks

**R03.** Gulledge, A. T., et al. (2013). A sodium-pump-mediated afterhyperpolarization in pyramidal neurons. *Journal of Neuroscience, 33*, 13025–13041. [DOI: 10.1523/JNEUROSCI.0220-13.2013](https://doi.org/10.1523/JNEUROSCI.0220-13.2013). [Full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC3735883/).

Role: physiological context for electrogenic pumping and prolonged AHP. The simulator does not implement the dynamic pump response reported in this paper; basal pump density is algebraically derived, not fitted.

**R04.** Bucher, D., & Goaillard, J.-M. (2011). Beyond faithful conduction: short-term dynamics, neuromodulation, and long-term regulation of spike propagation in the axon. *Progress in Neurobiology, 94*, 307–346. [DOI: 10.1016/j.pneurobio.2011.06.001](https://doi.org/10.1016/j.pneurobio.2011.06.001).

Role: context for excitability and conduction. The present single-compartment model does not simulate axonal propagation.

**R05.** Gouwens, N. W., et al. (2019). Classification of electrophysiological and morphological neuron types in the mouse visual cortex. *Nature Neuroscience, 22*, 1182–1195. [DOI: 10.1038/s41593-019-0417-0](https://doi.org/10.1038/s41593-019-0417-0). [Allen Cell Types Database](https://celltypes.brain-map.org/).

Role: proposed future experimental benchmark; not used in fitting or numerical acceptance.

## Constants and transport stoichiometry

**R06.** NIST. [Fundamental physical constants (CODATA)](https://physics.nist.gov/cuu/Constants/). Faraday and Avogadro constants used to convert current into equivalent whole-compartment monovalent ionic flux.

**R07.** *Na⁺/K⁺-pump and neurotransmitter membrane receptors* (2018). [PubMed 30488358](https://pubmed.ncbi.nlm.nih.gov/30488358/) · [PMC6267510](https://pmc.ncbi.nlm.nih.gov/articles/PMC6267510/). Cited in the Step 4 registry for pump stoichiometry (3 Na⁺ out / 2 K⁺ in); no kinetic fit.

## Historical antecedents

The following were recorded in the original register via R01/R02, not independently audited as numerical sources for this project:

- Traub, R. D., & Miles, R. (1991). *Neuronal Networks of the Hippocampus*. Cambridge University Press.
- Yamada, W. M., Koch, C., & Adams, P. R. (1989). Multiple channels and calcium dynamics. In *Methods in Neuronal Modeling* (Koch & Segev, eds.), MIT Press, pp. 97–134.

The original register is preserved in [docs/history/REFERENCES.md](docs/history/REFERENCES.md). For artwork sources see [ATTRIBUTION.md](ATTRIBUTION.md).
