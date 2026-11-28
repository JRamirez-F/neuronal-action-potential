# Model 0.3.3 — NaV asset candidate 1

Images are obtained from BioDraws.com (https://biodraws.com/). Adapted from the user-provided recolored open SVG; reference inactivated/closed BioDraws drawings used for visual guidance. Adapted artwork licensed CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Changes: state-specific blue shading, amber gradient particle, tapered inward lower-pore deformation for closed, redrawn compatible tether curves and inactivation particle placement, common padded artboard, named vector paths. Original source unchanged.

## Files
- nav_closed.svg, nav_open.svg, nav_inactivated.svg: editable standalone SVGs with identical viewBox `-4 -4 295.1 479.9`. Extracellular at top.
- nav_transition_preview.html: offline interactive single-channel morph. The play sequence is a visual demonstration, including a direct graphical transition from inactivated to closed for recovery, not a single-channel kinetic scheme.
- nav_geometry.json: compatible absolute path commands, tether and particle coordinates, palette.
- nav_states_preview.png: actual SVG renders.

The original open body is preserved, apart from palette adjustments and removal of invisible duplicate paths. The closed state uses a tapered horizontal deformation of the side domains. The inactivated state uses the open body with amber occlusion. Tether curves approximate the source. No physiological parameters or simulator files changed. Transitions are graphical only; future integration must preserve deterministic seeking, exact population fractions and current-driven flux. SVG artboard is based on the supplied template rather than earlier provisional 200 × 280 coordinates. Membrane anchors to be finalized with the bilayer asset. No embedded ions or membrane.
