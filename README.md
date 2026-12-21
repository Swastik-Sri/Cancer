# Safety-Interlocked Genetic Circuits for Tumor-Targeting Bacterial Therapy

**Author:** Swastik Srivastava (ORCID: [0009-0005-8832-0280](https://orcid.org/0009-0005-8832-0280))  
**Affiliation:** Department of Electrical Engineering, Dayalbagh Educational Institute, Agra, India  
**Contact:** srivastavaswastik90@gmail.com  
**Target Venue:** *BioSystems* (Research Article)  
**Validation Scope:** Conceptual architecture, discrete state-table and CTL temporal-property checking, and biophysical simulation; no wet-lab, animal, or clinical validation has been performed.

---

## Overview

This repository accompanies the manuscript *"A Formal Logic-Gate and Biophysical Specification Framework for Safety-Interlocked Genetic Circuits in Tumor-Targeting Bacterial Therapy"*. It provides:

1. **Three-Layer Safety-Interlock Architecture (`make_framework_figure_v2.py` / `figure1_architecture.png`):**
   - **Layer 1 (Targeting & Authorization):** Local hypoxia ($H_{i,t}$), local quorum density ($Q_{i,t}$), external clinician ultrasound enable ($T(x_{i,t}, t)$), and optional persistence debounce ($D_{i,t}$).
   - **Layer 2 (Active Latched Safety Supervision):** Active fault ($S_{i,t}$) and permissive survival cue ($M_t$) latched via $Z_{i,0} = S_{i,0} \vee \neg M_0$ and $Z_{i,t} = Z_{i,t-1} \vee S_{i,t} \vee \neg M_t$.
   - **Layer 3 (Non-Lytic Shutdown & Orthogonal Passive Containment):** Non-lytic kill-switch actuation ($\gamma_Z = \ln 2 / \tau_{\text{kill}}$) paired with permissive-high passive containment ($A_{\text{sys}}(t)$ vs. niche-restricted $A_{\text{niche}}(x)$), defining colonization-sustained release $\text{Sustain}_{i,t} = R_{i,t} \wedge A_{i,t}$.
2. **Two-Part Verilog Specification (`safety_interlock.v`):**
   - `safety_interlock_comb`: strictly combinational Cello-compatible module (`assign` gates only).
   - `safety_interlock_rtl`: behavioral sequential RTL module capturing the synchronous latch (`~Z_next` gating `R` with zero 1-cycle leak) and dwell counter.
3. **Verification, ABM Benchmark, Sensitivity Sweeps & ODE/Stochastic Solver (`simulation_v2.py`):**
   - **Part A:** Exhaustive 16-state and 128-state Boolean tables + exact 44-state finite-state CTL specification checker (`5` `AG` safety invariants + `4` `EF` non-vacuous liveness checks PASS).
   - **Part B:** 30-seed matched-trajectory 2D agent-based benchmark across 12 policies (including `Chien-style`, `Deadman-only`, `T only`, `T ∧ ¬Z` ablations, and `Core PK Lag`) with live-only quorum recomputation (`abm_multiseed_metrics.csv`, `stress_test_summary.csv`, `figure2_abm_benchmark.png`).
   - **Part C:** 15-seed one-factor sweeps, calibrated diffusing 2D autoinducer check, and 48-run Joint Monte Carlo (`Spearman ρ`) global sensitivity analysis (`sensitivity_summary.csv`, `figure3_sensitivity.png`).
   - **Part D:** Continuous-time leaky Hill ($n_T = 8.0$) + stochastic Langevin false-latching on $dz/dt$ + cooperative repression $f_R(z)$ + dual-escape 4-compartment ODE + branching-process extinction contours (`ode_summary.csv`, `figure4_ode_dynamics.png`).

---

## Quick Start

```bash
pip install -r requirements.txt
python make_framework_figure_v2.py
python simulation_v2.py
python build_docx.py
```

---

## Repository Contents

| File | Description |
| :--- | :--- |
| `manuscript_revised.md` | Full manuscript source (Markdown + LaTeX equations) |
| `manuscript_final.docx` | Formatted Word manuscript (`0` conversion artifacts, 4 embedded 300 DPI figures, 7 tables) |
| `safety_interlock.v` | Combinational Cello-compatible Verilog + behavioral sequential RTL |
| `simulation_v2.py` | CTL verifier, 30-seed ABM benchmark, sensitivity sweeps, and ODE solver |
| `make_framework_figure_v2.py` | Generates `figure1_architecture.{png,svg}` |
| `build_docx.py` | Converts `manuscript_revised.md` into formatted `.docx` |
| `truth_table.csv`, `truth_table_full_128.csv`, `ctl_verification.csv` | Discrete state-table and CTL verification outputs |
| `abm_multiseed_metrics.csv`, `stress_test_summary.csv`, `sensitivity_summary.csv`, `ode_summary.csv` | Quantitative simulation outputs |
| `figure1_architecture.*` – `figure4_ode_dynamics.*` | Publication figures (300 DPI PNG + vector SVG) |

## License

Released under the [MIT License](LICENSE).
