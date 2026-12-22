# A Formal Logic-Gate and Biophysical Specification Framework for Safety-Interlocked Genetic Circuits in Tumor-Targeting Bacterial Therapy

**Swastik Srivastava**  
Department of Electrical Engineering, Dayalbagh Educational Institute, Agra, India  
ORCID: https://orcid.org/0009-0005-8832-0280  
Corresponding author: srivastavaswastik90@gmail.com

**Manuscript type:** Research Article  
**Validation scope:** Conceptual architecture, discrete/probabilistic formal verification, and hybrid biophysical simulation; no wet-lab, animal, or clinical validation has been performed.

---

## Abstract

Live tumor-targeting bacteria couple localized colonization with *in situ* payload delivery, yet potent living therapeutics require stronger safety guarantees than tumor tropism alone. Although hypoxia promoters, quorum lysis, ultrasound thermal switches, multi-biosensor AND gates, surface encapsulation, and kill switches have been demonstrated experimentally, they are rarely formalized as an end-to-end safety architecture. Here we specify a chassis-independent, three-layer safety interlock backed by verified Verilog (`safety_interlock.v`: combinational Cello-compatible plus sequential RTL modules), an *Escherichia coli* Nissle 1917 insulated chromosomal blueprint (~19.4 kb), and a PRISM 4.0 probabilistic model (`safety_interlock.pm`). The specification separates targeting and clinician authorization ($H_{i,t}$, $Q_{i,t}$, $T(x_{i,t},t)$, debounce $D_{i,t}$) from active latched supervision ($Z_{i,t} = Z_{i,t-1} \vee S_{i,t} \vee \neg M_t$, gating $R_{i,t} = H_{i,t} \wedge Q_{i,t} \wedge T_{i,t} \wedge \neg Z_{i,t}$) and orthogonal passive containment ($\text{Sustain}_{i,t} = R_{i,t} \wedge A_{i,t}$). We distinguish clinician-withdrawn systemic auxotrophy ($A_{\text{sys}}(t)$, sharing silent-fault failure with $M_t$) from niche-restricted spatial auxotrophy ($A_{\text{niche}}(x)$), and non-lytic Cas9 cleavage from acute endotoxin shock. Design-time CTL checking (44 reachable states), cycle-accurate RTL waveforms (`768` combinational vectors plus reset-corruption checks), and exact finite-horizon PCTL analysis confirm shutdown dominance, non-vacuous liveness, and noise-hardened false-latching tradeoffs. Across 30-seed benchmarks (12 policies including `Chien-style`, `Deadman-only`, `T ∧ ¬Z`, and `Core PK Lag`), 48-run Joint Monte Carlo sweeps, ODEs, and a 20-seed coupled proliferating spatiotemporal hybrid model, threshold hardening recovers `+15.8%` intratumoral payload while non-lytic arrest lowers peak endotoxin shock `11.45×`.

**Keywords:** synthetic biology; bacterial cancer therapy; genetic logic gates; biocontainment; probabilistic model checking; safety interlock

---

## 1. Introduction

Engineered and attenuated bacteria occupy a distinct niche in oncology drug delivery [1, 2]. Unlike passive nanoparticles or systemic biologics, living bacterial vectors actively sense microenvironmental cues, replicate selectively within poorly perfused tumor cores, synthesize macromolecular payloads locally, and stimulate innate and adaptive antitumor immunity. Obligate anaerobic *Clostridium novyi*-NT spores germinate preferentially within necrotic, hypoxic tumor cores [3, 4]; attenuated *Salmonella enterica* serovar Typhimurium strains combine tumor tropism with engineered attenuation, hypoxia-inducible promoters, and quorum-synchronized lysis [5–7]; anaerobic *Bifidobacterium longum* selectively colonizes hypoxic regions [8]; and attenuated *Listeria monocytogenes* vectors deliver tumor-associated antigens intracellularly to drive cellular immunity [9]. Engineered probiotic chassis such as *Escherichia coli* Nissle 1917 further extend this repertoire through quorum-synchronized immunomodulator release [10, 11], ultrasound-controllable thermal switches [12], CRISPR-based kill switches [13], multi-input tumor-microenvironment biosensors [14], inducible surface encapsulation [15], and clinical-stage immunotherapies such as SYNB1891 [16].

The biological autonomy that makes bacteria therapeutically attractive simultaneously creates an acute safety-engineering challenge. Living therapeutics proliferate, migrate across anatomical boundaries, respond to off-target physiological states (such as sterile inflammation or abscess formation), and accumulate mutations under selective pressure. Early clinical translation underscores why natural tropism and genetic attenuation are insufficient abstractions for deployment safety. In a phase I clinical trial of intratumoral *C. novyi*-NT spores, localized tumor lysis was accompanied by dose-limiting sepsis and gas gangrene [4]. Similarly, intravenous administration of attenuated *S. typhimurium* VNP20009 demonstrated dose-dependent toxicity alongside limited objective tumor regression in metastatic melanoma [5]. Importantly, severe clinical toxicity in microbial oncology is frequently driven by **viable bacterial biomass, necrotic tissue breakdown, and host inflammatory/endotoxin responses** even in the absence of therapeutic payload expression—a distinction that demands separating non-lytic containment from acute lytic kill switches.

Synthetic biology already provides mature molecular primitives for each function. Modular bacterial AND and NOR gates enable multi-signal integration [17–19], automated genetic circuit compilers map combinational Verilog hardware specifications onto transcriptional parts [20, 21], bistable toggle switches encode durable cellular memory [22, 23], and quorum-sensing oscillators coordinate population-wide control and lysis [7, 10, 11, 24]. Spatially targeted focused ultrasound (FUS) coupled to thermal repressor switches provides a non-invasive external authorization channel [12, 25, 26]. On the containment side, Deadman and Passcode kill switches [27], evolutionarily stabilized toxin–antitoxin modules [28], redundant CRISPR-based containment circuits [13], multilayered riboregulator safeguards [29], synthetic amino-acid auxotrophies [30], multi-biosensor essential-gene AND gates [14], and inducible capsular polysaccharide shielding [15] offer complementary mechanisms to restrict persistence, biomass toxicity, and escape [31].

What remains underdeveloped is a unified safety-interlock specification linking these primitives with explicit state semantics. Individual components are typically characterized in isolation—a promoter by its fold-induction, a quorum switch by its density threshold, a kill switch by its escape frequency—leaving system-level safety semantics implicit. Critical architectural questions often remain unformalized: Which signal conjunction is necessary for payload release? Does a safety fault latch permanently, or can a transient fault clear and permit reactivation? Does a dwell timer serve as a noise-rejecting debounce filter or as an autonomous bypass of clinician authorization? How much specificity do endogenous tumor gates ($H, Q$) add once FUS ($T$) and shutdown ($Z$) exist, and how severely do poor intratumoral ligand perfusion and proliferative burst noise degrade efficacy and containment?

This work addresses that formalization gap through six contributions:

1. **Three-Layer Interlock Specification & Common-Mode Analysis:** A chassis-independent architecture separating targeting/authorization (Layer 1), active latched safety supervision (Layer 2), and passive containment plus shutdown actuation (Layer 3), explicitly distinguishing clinician-withdrawn systemic auxotrophy ($A_{\text{sys}}(t)$) from niche-restricted spatial auxotrophy ($A_{\text{niche}}(x)$) and non-lytic cleavage from lytic endotoxin risk.
2. **Concrete *E. coli* Nissle 1917 Blueprint & Two-Part Verified Verilog:** An insulated chromosomal blueprint (~19.4 kb across non-overlapping loci) mapping all eight signals—including explicit split-T7 / repressor-operator AND/NOT wiring for payload actuation—onto orthogonal regulators (`TetR`, `CymR`, `LacI`, `PhlF/AmtR`, `TcI42`), paired with `safety_interlock.v` (Appendix A) verified across 768 combinational vectors and cycle-accurate sequential waveforms (`rtl_testbench.csv`).
3. **Design-Time CTL & PRISM 4.0 PCTL Verification:** Indexed Boolean equations using unambiguous operators ($\vee, \wedge, \neg$), a 44-state reachable Kripke CTL check verifying safety (`AG`) and non-vacuous liveness (`EF`) invariants (`ctl_verification.csv`), plus an exported **PRISM 4.0 DTMC model** (`safety_interlock.pm`) computing exact finite-horizon PCTL failure and false-latch probabilities (`pctl_verification.csv`).
4. **Calibrated Continuous-Time, Stochastic & Dual-Escape ODEs:** Leaky Hill transfer curves with an output-promoter floor ($\epsilon_{\text{out}}$), literature-calibrated thermal cooperativity ($n_T = 8.0$), stochastic Langevin false-latching on $z(t)$, cooperative Hill repression ($f_R(z)$), branching-process extinction contours, and dual-escape dynamics.
5. **Matched-Trajectory Benchmark, Published Comparators & Joint Monte Carlo Sweeps:** A 30-seed agent-based benchmark across twelve policies—including `Chien-style`, `Deadman-only`, `T only`, `T ∧ ¬Z`, and `Core PK Lag`—plus single-factor sweeps and a 48-run Joint Monte Carlo (`Spearman ρ`) global sensitivity analysis.
6. **Coupled Spatiotemporal Hybrid Simulation:** A 20-seed proliferating, migrating 2D cohort unifying spatial autoinducer diffusion, continuous Hill leakage, per-cell stochastic Langevin $dz_i/dt$, replication-linked escape ($\lambda_Z, \lambda_A$), and acute lytic vs. non-lytic endotoxin dynamics (`hybrid_coupled_summary.csv`, Figure 5).

This manuscript is a conceptual control specification and computational design framework; no wet-lab constructs, animal studies, or clinical interventions are claimed.

---

## 2. Related Work and Mechanistic Grounding

### 2.1 Bacterial therapeutic platforms supply heterogeneous activation and safety primitives

Major bacterial cancer-therapy chassis do not share a single biological "tumor switch" (Table 1). This heterogeneity motivates an abstract, chassis-independent logical architecture whose roles can be instantiated differently depending on the organism, intracellular versus extracellular niche, dosing route, and clinical indication.

**Table 1. Mechanistic grounding of framework roles across bacterial cancer-therapy platforms.**

| Platform | Activation or Localization Mechanism | Existing Safety Mechanism in Cited Literature | Framework Role & Architectural Limitation |
| :--- | :--- | :--- | :--- |
| *C. novyi*-NT | Obligate anaerobe; spore germination restricted to hypoxic tumor cores [3, 4] | Deletion of major alpha-toxin pathogenicity locus | Strong precedent for $H$; natural hypoxia tropism lacks external shutoff ($T/S$) and suffered clinical sepsis/gas gangrene [4]. |
| Attenuated *S. typhimurium* | Tumor tropism; engineered HIP-1 hypoxia promoter [5, 6]; quorum-synchronized lysis [7] | VNP20009 purine auxotrophy and lipid A (*msbB*) endotoxin modification [5] | Supports $H$, $Q$ (via SLC [7]), passive $A$, and LPS attenuation; systemic colonization and toxicity remain decoupled [5]. |
| *Bifidobacterium longum* | Anaerobic localization and selective proliferation in hypoxic solid tumors [8] | Non-pathogenic commensal profile and anaerobic growth restriction | Precedent for $H$; lacks engineered active kill switch ($Z$) or external enable ($T$) in foundational work. |
| Attenuated *L. monocytogenes* | Intracellular antigen delivery inside APCs and T-cell stimulation [9] | Dual *actA/inlB* virulence deletions | Shows independent supervision ($S/M/Z$) and attenuation ($A$) generalize; intracellular niche constrains extracellular $Q$ and $M$. |
| Engineered *E. coli* Nissle 1917 | Quorum lysis [10, 11], FUS thermal switches [12], hypoxia+lactate AND biosensors [14] | Redundant CRISPR kill switches [13]; programmable `iCAP` encapsulation [15]; auxotrophic clinical chassis SYNB1891 [16] | Broadest experimental part set covering $H, Q, T, Z, A_{\text{niche}}$, and biomass/immune shielding [10–16]. |

*Clostridium* provides the clearest natural coupling between hypoxia and activation [3], while phase I clinical experience exposed severe off-target and systemic toxicity risks [4]. *Salmonella* demonstrates engineered hypoxia gating via HIP-1 [6], metabolic and endotoxin attenuation via purine auxotrophy and *msbB* deletion in VNP20009 [5], and synchronized quorum lysis *in vivo* [7]. *Bifidobacterium* confirms anaerobic localization in an unrelated genus [8], whereas *Listeria* vaccines (ANZ-100/CRS-207) illustrate an intracellular immunotherapy paradigm where host membranes complicate extracellular quorum accumulation ($Q$) and small-molecule survival cue ($M$) delivery [9]. *E. coli* Nissle 1917 supplies individual experimental precedents for quorum-delivered nanobodies [10, 11], FUS thermal switches [12], CRISPR-Cas9 kill switches [13], **multi-biosensor hypoxia + lactate AND-gate essential-gene tropism** (Chien et al. [14]), **inducible capsular polysaccharide (`iCAP`) surface encapsulation** (Harimoto et al. [15]), and clinical translation of an auxotrophic STING-agonist strain (`SYNB1891`, a $\Delta dapA\;\Delta thyA$ dual diaminopimelic acid [DAP]/thymidine auxotroph [16]).

### 2.2 Genetic logic primitives, quorum gating, and cellular memory hazards

Modular transcriptional AND gates [17], multicellular NOR wiring [18], and layered single-cell logic programs [19] establish that multi-input decision circuits are biologically realizable in bacteria. Automated design tools such as Cello [20] and Cello 2.0 [21] compile combinational Verilog hardware descriptions into genetic gate assignments, while probabilistic and hybrid model checkers such as PRISM [32] formalize stochastic and timed verification of biological transition systems. The present framework adopts the specification discipline of digital design—named signals, explicit polarity, truth tables, verified Verilog modules, and temporal/probabilistic property checking—at the policy level preceding DNA synthesis.

Genetic memory introduces asymmetric risks in safety-critical circuits. Latching an emergency shutdown state ($Z$) via bistable transcriptional feedback [22, 23] or CRISPR chromosome cleavage [13] is desirable because it prevents transient faults from clearing and re-enabling payload expression. Conversely, latching a release-permissive state can preserve stale authorization after microenvironmental conditions change. Likewise, quorum sensing [24] and synchronized lysis circuits (SLCs) [7, 10, 11] provide credible population-scale control ($Q$), yet two distinctions are essential: (i) cell density is not synonymous with tumor identity (dense aggregates in abscesses or biofilms can satisfy $Q$ outside the target lesion), and (ii) **non-lytic quorum-activated promoters** fit directly into the transcriptional gate $R_{i,t}$, whereas **lytic SLCs** couple $Q = 1$ directly to phage-mediated cell death ($\phi X174 E$), generating pulsed release and endogenous density oscillations that interact nonlinearly with $T$ and $Z$.

### 2.3 External actuation, administration routes, endotoxin hazards, and common-mode failures

Focused-ultrasound thermal switches provide spatiotemporal clinician authorization ($T$) by converting non-invasive acoustic heating into localized gene expression *in vivo* [12, 25, 26]. Piraner et al. [25] characterized engineered thermal bioswitches (`TlpA36`, `TcI42`) with sigmoidal steepness spanning a few degrees Celsius around transition thresholds, and Abedi et al. [12] demonstrated `TcI42` ($T_m \approx 42^\circ\text{C}$) and `TlpA39` ($T_m \approx 39^\circ\text{C}$) driving **Bxb1 serine integrase** in *E. coli* Nissle 1917. Choosing a reversible thermal architecture over Bxb1 memory avoids stale authorization after cell migration, but imposes a **CEM43 cumulative thermal-dose tradeoff**: holding mild hyperthermia ($\ge 42^\circ\text{C}$) continuously for multi-hour therapy risks normal-tissue thermal damage compared with brief FUS pulses triggering integrase memory.

Evaluating safety architectures also requires separating **administration route effects and two distinct failure dimensions**:

1. **Dosing route implications:** Intravenous (IV) administration creates immediate systemic blood and organ exposure—demanding orthogonal niche auxotrophy ($A_{\text{niche}}$), surface shielding (`iCAP`), and verified pre-administration $M_0=1$ priming. Oral delivery passes through the anaerobic gut lumen, risking ectopic FNR hypoxia activation [14] in enteric commensal niches, whereas intratumoral injection reduces initial systemic seeding but remains susceptible to vascular intravasation into bloodstream circulation.
2. **Non-lytic vs. lytic shutdown toxicity:** Triggering a **lytic** kill switch (e.g., $\phi X174 E$ or pore-forming toxins) at high systemic bacterial burden acutely releases lipopolysaccharide (LPS) and cell-wall debris, risking septic shock. By contrast, **non-lytic growth arrest or intracellular Cas9 chromosome cleavage** [13, 28] halts division and transcription without sudden membrane rupture. Layers 1–3 directly govern *payload release* and *viable biomass expansion*, whereas acute endotoxin reactogenicity requires orthogonal **chassis-level structural attenuation** (such as *msbB* lipid A modification [5] or inducible `iCAP` encapsulation [15]).
3. **Systemic vs. spatial common-mode failure between $M_t$ and $A$:** Active kill switches ($M_t, S_{i,t} \to Z_{i,t}$) [13, 27, 28] and passive containment ($A$) [5, 14, 29, 30] use orthogonal *intracellular* mechanisms [31]. However, if $A$ is implemented as a **clinician-withdrawn systemic supplement** ($A_{\text{sys}}(t)$, e.g., an orally dosed synthetic amino acid), withdrawing $M_t$ and $A_{\text{sys}}(t)$ relies on the **same clinical fault-detection trigger**: during a *silent fault* ($S=0$, $M$ and $A_{\text{sys}}$ both still administered), neither engages. By contrast, **niche-restricted auxotrophy** ($A_{\text{niche}}(x)$)—such as essential genes gated by hypoxia + lactate AND logic [14]—suppresses growth in **healthy normoxic, normolactate organs and the bloodstream** without fault detection, breaking the systemic common-mode failure of $A_{\text{sys}}$ (while acknowledging that abscesses, necrotic infections, and ischemic tissues can also supply hypoxia and lactate).

---

## 3. Proposed Safety-Interlock Specification

### 3.1 Six Engineering Requirements

1. **Multi-Cue Coincidence:** No single endogenous cue ($H$ or $Q$ alone) may trigger payload release.
2. **External Authorization:** Clinician-directed actuation ($T$) is required in the baseline configuration; any autonomous relaxation must be declared explicitly as a distinct operating mode.
3. **Active Shutdown Latching:** Emergency shutdown ($Z$) must override every permissive targeting state and latch upon fault assertion ($S = 1$) or loss of an active permissive survival cue ($M = 0$).
4. **Orthogonal Spatial & Non-Lytic Defense-in-Depth:** Passive containment ($A$) must operate independently of the transcriptional logic circuit and enforce strict net negative growth when non-permissive ($A = 0$: $\mu_{\text{growth}}(0) - \delta(0) < 0$; marginal equality $= 0$ merely halts expansion without clearing mutants). Whenever systemic silent faults are possible, $A$ should include niche-restricted spatial containment ($A_{\text{niche}}(x)$) rather than relying solely on clinician-withdrawn $A_{\text{sys}}(t)$, and $Z$ should favor non-lytic chromosome cleavage or growth arrest to limit acute LPS release.
5. **Unambiguous State Semantics:** Any persistence filter ($D$) must distinguish between noise-rejecting debouncing (conjunctive, self-resetting) and clinician-free fallback (disjunctive), with explicit reset rules.
6. **Biophysical Verifiability:** Every discrete state transition must map to continuous transfer functions, explicit latching kinetics, noise-margin bounds, and empirical fault-injection acceptance criteria.

### 3.2 Signal Definitions, Indexing, and *E. coli* Nissle 1917 Reference Blueprint

Local signals are indexed by agent/cell $i$ and discrete step $t$ ($H_{i,t}, Q_{i,t}, D_{i,t}, S_{i,t}, Z_{i,t}, R_{i,t}$), external authorization depends on position and time ($T(x_{i,t}, t)$), permissive ligand $M_t$ acts systemically (with position-attenuated diffusion in poorly perfused cores), and passive containment separates into niche-restricted $A_{\text{niche}}(x_{i,t})$ and systemic $A_{\text{sys}}(t)$ (Table 2). All safety-permissive cues ($M_t, A$) use **permissive-high** polarity ($1$ = permissive; $0$ = shutoff/non-permissive), while $S_{i,t}$ is **fault-high** ($0$ = nominal; $1$ = fault). At $t = 0$, $Z_{i,0} = S_{i,0} \vee \neg M_0$, requiring $M_0 = 1, S_{i,0} = 0$ at dosing.

**Table 2. Formal signal definitions, polarities, biological implementations, and principal failure modes.**

| Signal | Polarity | Logical Meaning | Plausible Biological / Physical Implementation | Principal Failure Mode |
| :--- | :--- | :--- | :--- | :--- |
| $H_{i,t}$ | Active-high ($0/1$) | Local hypoxia ($O_2 < K_H$) | `P_HIP1` or `P_pepT` FNR-regulated hypoxia promoter [3, 6, 14] | Sterile inflammation, ischemia, or gut lumen hypoxia |
| $Q_{i,t}$ | Active-high ($0/1$) | Local live density ($c > K_Q$) | Non-lytic LuxI/LuxR quorum promoter (or pulsed SLC) [7, 10, 11, 24] | Dense non-target biofilm, abscess, or necrotic infection |
| $T(x_{i,t},t)$ | Active-high ($0/1$) | Clinician external enable | Reversible `TcI42` ($T_m \approx 42^\circ\text{C}$) thermal repressor (or `TlpA` $43^\circ\text{C}$) [12, 25] | Focal spillover, fever if $T_m < 41^\circ\text{C}$, or CEM43 heating burden |
| $D_{i,t}$ | Active-high ($0/1$) | Persistence debounce ($\tau$ steps of $H \wedge Q$) | Coherent type-1 feed-forward loop (C1-FFL) via ECF $\sigma$-factor + `ssrA` | Stale state persists after migration if reset is slow |
| $S_{i,t}$ | Fault-high ($0$ nominal) | Active safety fault or clinician stop | Orthogonal chemical stop inducer [13, 27, 28] | Silent failure ($S=0$ during adverse event); poor core PK delivery |
| $M_t$ | Permissive-high ($1$ nominal) | Administered survival cue ($M_0 = 1$) | Cumate (`P_cym/CymR`) survival cue repressing kill switch | Premature core washout causes false kill; ligand mimicry bypasses shutoff |
| $A_{\text{niche}} / A_{\text{sys}}$ | Permissive-high ($1$ = permissive; $0$ = contained) | Spatial normoxic/normolactate or systemic barrier | Hypoxia+lactate AND-gated $\Delta asd\;\Delta glmS$ [14], synthetic AA [30], riboregulator [29] | Abscess/ischemia confounds; cross-feeding/reversion ($\lambda_A$); $A_{\text{sys}}$ shares silent-fault failure with $M_t$ |
| $Z_{i,t}$ | Shutdown-high ($0$ nominal) | Latched active emergency shutdown | Non-lytic redundant CRISPR-Cas9 cleavage or toxin–antitoxin [13, 28] | Finite $\tau_{\text{kill}}$, mutational escape, burst false-latching, or acute LPS if lytic |

Table 3 outlines a hypothetical **reference blueprint in *E. coli* Nissle 1917** combining literature-characterized parts across strictly orthogonal regulators (`TetR`, `CymR`, `LacI`, `PhlF`, `AmtR`, `TcI42`, `ecf11`), non-overlapping chromosomal loci (`malEK`, `lacZ`, `yicS/nepI`, `intC`, `attTn7`, `ybbD/nth`), non-homologous hypoxia promoters (`P_HIP1` vs. `P_pepT`), and an explicit split-T7 / operator-repressed AND/NOT payload actuator; experimental multi-module burden, crosstalk, and *in vivo* stability remain unvalidated.

**Table 3. Concrete *E. coli* Nissle 1917 reference genetic blueprint for the three-layer safety interlock.**

| Role | Concrete Genetic Parts (*E. coli* Nissle 1917) | Approx. Size (kb) | Recommended Locus | Orthogonality & Burden Mitigation Notes |
| :--- | :--- | :---: | :--- | :--- |
| $H$ (Hypoxia) | `P_HIP1` (*Salmonella*-engineered FNR promoter [6], heterologous in EcN) | ~0.3 | `malEK` | Distinct sequence from endogenous `P_pepT` ($A_{\text{niche}}$) avoids homologous recombination; shared FNR loss fails safe |
| $Q$ (Density) | `P_luxI-luxI` + `luxR` driving `P_lux` (non-lytic) | ~2.1 | `lacZ` locus | Non-lytic `P_lux` avoids autonomous lysis oscillations; orthogonal to `P_lac-kfiC` |
| $T$ (External) | `TcI42` ($T_m \approx 42^\circ\text{C}$ [12, 25]) + `P_lambda` derepression of `T7 RNA pol` | ~1.5 | `yicS/nepI` | Rejects $\le 40^\circ\text{C}$ fevers (unlike `TlpA39` at $\sim 39^\circ\text{C}$); reversible gating avoids Bxb1 memory but requires CEM43 thermal-dose budgeting |
| $D$ (Debounce) | C1-FFL: `P_HQ` $\to$ `ecf11` (ECF $\sigma$-factor, `ssrA/LAA`-tagged) + `P_HQ+ecf11` | ~1.0 | Co-located with $H/Q$ | Arabinose-independent synthetic activator; rapid `ssrA` proteolysis resets when $H \wedge Q = 0$ |
| $R$ (AND/NOT Gate & Payload) | Split T7 RNAP (`P_HIP1`$\to$`T7N`, `P_lux`$\to$`T7C`, `TcI42`-gated assembly [17]) + `P_T7-PhlFO` payload cassette (`RiboJ` + `L3S2P21` insulators) | ~2.2 | `intC` | Physically computes $H \wedge Q \wedge T \wedge \neg Z$: `RiboJ`/synthetic terminators block read-through; `PhlF` ($Z=1$) directly represses payload transcription |
| $S / M \to Z$ | `aTc/TetR` ($S$) + `cumate/CymR` ($M$) $\to$ bistable `PhlF/AmtR` toggle [20, 22] + redundant `SpCas9` (~4.1 kb) + multi-locus gRNAs [13] | ~9.0 | Split across `attTn7` & `ybbD/nth` | Synthetic `PhlF/AmtR` latch eliminates $\lambda$ `cI`/operator crosstalk with Layer 1 `TcI42`; `CymR` ($M$) is orthogonal to `TetR` ($S$) and `LacI` (`iCAP`); `attTn7` avoids $\Delta glmS$; non-lytic Cas9 limits acute LPS burst |
| $A_{\text{niche}}$ + LPS | `P_pepT` (endogenous EcN hypoxia) + `P_lldPRD` (lactate) AND-gated $\Delta asd\;\Delta glmS$ [14] + $\Delta kfiC$ with IPTG-inducible `P_lac-kfiC` (`iCAP`) [15] | ~3.3 | Native `asd` / `glmS` / `kfiC` | Hypoxia + lactate restricts healthy normoxic/normolactate tissues [14] (abscesses/ischemia remain confounds); IPTG `iCAP` [15] operates independently of cumate ($M$) |
| **Total Footprint** | **Single-copy chromosomally integrated insulated stack** | **~19.4 kb** | **Non-overlapping loci** | **Chromosomal single-copy integration avoids plasmid loss and limits heterologous proteome load [13, 23, 31]** |

### 3.3 Boolean Equations, Two-Part Verilog Specification, and Reconciled Timescales

Using $\vee$ for logical OR, $\wedge$ for logical AND, and $\neg$ for logical NOT, the latch initializes at $t = 0$ and updates recursively for $t \ge 1$:

$$Z_{i,0} = S_{i,0} \vee \neg M_0, \qquad Z_{i,t} = Z_{i,t-1} \vee S_{i,t} \vee \neg M_t \quad (t \ge 1)$$

By De Morgan's law, $\neg Z_{i,t} = \neg Z_{i,t-1} \wedge \neg S_{i,t} \wedge M_t$. Discrete transcriptional payload release is specified across three segregated operating modes (writing $T_{i,t} \equiv T(x_{i,t}, t)$):

1. **No-Persistence-Timer Baseline Mode** *(stateful via latched $Z_{i,t-1}$)*: $R_{i,t} = H_{i,t} \wedge Q_{i,t} \wedge T_{i,t} \wedge \neg Z_{i,t}$
2. **Noise-Hardened Debounced Mode ($D_{i,t}$):** Using 0-based indexing ($t \in \{0, 1, \dots\}$), for $t \ge \tau - 1$, $D_{i,t} = 1$ iff $H_{i,u} \wedge Q_{i,u} = 1$ continuously over $u \in [t-\tau+1, t]$ and $Z_{i,t} = 0$ ($D_{i,t} = 0$ for $t < \tau - 1$), resetting immediately whenever $H_{i,t} \wedge Q_{i,t} = 0$ or $Z_{i,t} = 1$: $R_{i,t}^{\text{deb}} = H_{i,t} \wedge Q_{i,t} \wedge D_{i,t} \wedge T_{i,t} \wedge \neg Z_{i,t}$
3. **Autonomous Fallback Mode (Relaxed Authorization):** $R_{i,t}^{\text{auto}} = H_{i,t} \wedge Q_{i,t} \wedge (T_{i,t} \vee D_{i,t}) \wedge \neg Z_{i,t}$

Rather than conflating passive growth containment ($A_{i,t}$) with transcriptional release gating, Layer 3 defines **colonization-sustained release** $\text{Sustain}_{i,t} = R_{i,t} \wedge A_{i,t}$ as a steady-state physiological boundary condition: intact cells cannot expand indefinitely when $A_{i,t} = 0$. Across all three modes, mutual exclusion ($R_{i,t} \wedge Z_{i,t} = 0$ for $t \ge 0$) and monotonic latching ($Z_{i,t-1} = 1 \implies Z_{i,t} = 1$ and $R_{i,t} = 0$ for $t \ge 1$) hold identically.

Because standard Cello [20, 21] compiles **strictly combinational logic** (`assign` statements and structural gates, without clocked registers or feedback latches), `safety_interlock.v` (full listing in Appendix A) separates two modules:

- **`safety_interlock_comb`**: a strictly combinational Cello-compatible module mapping $(H, Q, T, D_{\text{in}}, S, M, A, Z_{\text{state}}) \to (Z_{\text{trig}}, R, \text{Sustain})$ where external stateful elements supply $Z_{\text{state}}$ and $D_{\text{in}}$ (compiling $>3$ inputs in Cello 2.0 [21] requires a custom User Constraints File [UCF], and $A$ is represented in `Sustain` solely as a logical steady-state abstraction rather than a transcriptional promoter input).
- **`safety_interlock_rtl`**: a behavioral sequential RTL module capturing the registered state latch (`Z <= Z_next`) and dwell counter (`dwell`), where `wire Z_next = (!rst_n) ? fault_now : (Z | fault_now);` drives the combinational **Mealy output** `assign R = hq & auth_gate & (~Z_next);` directly—preventing synchronous 1-cycle post-fault leakage and eliminating reset-cycle corruption even if uninitialized `Z` starts indeterminate. In continuous biological hardware, transcriptional repression ($f_R(z)$) and bistable toggle convergence ($k_z \sim 1.2\text{ h}^{-1}$) bridge this discrete clock step ($\Delta t = 0.5\text{ h}$) across multi-hour timescales (Section 3.5), while cell death lags over $\tau_{\text{kill}}$.

**Clinical re-arm decision protocol:** Because an irreversible chromosomal/bistable latch cannot be reset *in situ*, clinical re-arming follows four explicit gates: (1) confirming resolution of adverse inflammatory/sepsis clinical signs ($S \to 0$), (2) administering bactericidal antibiotics verified by negative blood cultures or systemic bioluminescence clearance, (3) re-establishing systemic permissive ligand ($M_0 = 1$), and (4) administering a freshly primed armed cohort.

![Three-layer safety-interlock architecture](figure1_architecture.png)  
**Figure 1. Three-layer safety-interlock architecture.** Layer 1 computes targeting coincidence ($H_{i,t} \wedge Q_{i,t}$), optional conjunctive persistence debouncing ($D_{i,t}$), and clinician authorization ($T(x_{i,t},t)$); the segregated dotted yellow relaxed-mode OR gate receives both $D_{i,t}$ and optional $T$. Layer 2 initializes $Z_{i,0} = S_{i,0} \vee \neg M_0$ and latches $Z_{i,t} = Z_{i,t-1} \vee S_{i,t} \vee \neg M_t$, overriding Layer 1 via $\neg Z_{i,t}$. Layer 3 separates the non-lytic kill-switch actuator ($\gamma_Z = \ln 2 / \tau_{\text{kill}}$) from permissive-high passive containment ($A = 1$: permissive; $A = 0$: $\mu_{\text{growth}} < \delta$), yielding colonization-sustained output $\text{Sustain} = R \wedge A$.

### 3.4 Design-Time Verification: Truth Tables, RTL Testbench, CTL & PRISM PCTL

Table 4 presents the **16-state nominal-supervision slice** ($M_t = 1, Z_{i,t-1} = 0, A_t = 1$, no persistence timer; `truth_table.csv`), alongside the 128-state table omitting $D_{i,t}$ (`truth_table_full_128.csv`, using matching `Sustain_t` headers). Beyond static Boolean tables, our verification suite performs three progressive checks:

1. **Finite-State Kripke CTL Verification (`ctl_verification.csv`):** Explores all **44 reachable states** of $(Z, \text{dwell} \in \{0..3\}, H, Q, T, S, M)$ under $\tau = 3$, verifying five safety (`AG`) properties (`AG((R_base | R_deb | R_auto) -> !Z)`, `AG(Z -> AX(Z))`, `AG((S | !M) -> Z)`, `AG(R_deb -> (D & H & Q & T & !Z))`, `AG(Z -> (dwell=0 & D=0))`) **plus four non-vacuity/liveness (`EF`) properties** (`EF(R_base)`, `EF(R_deb)`, `EF(R_auto)`, `EF(Z)`) from all armed states.
2. **Exhaustive Combinational & Cycle-Accurate RTL Testbench (`rtl_testbench.csv`):** Checks all $2^8 = 256$ input vectors across all three parameterizations of `safety_interlock_comb` (`768` total checks) and simulates `safety_interlock_rtl` across four adversarial multi-cycle waveforms (`Z_init=1` corrupt reset recovery, 0-cycle Mealy shutoff, $\tau=3$ debounce `[0,0,1,1]`, and autonomous fallback `[0,0,1]`).
3. **PRISM 4.0 DTMC / Finite-Horizon PCTL Model Checking (`safety_interlock.pm`, `pctl_verification.csv`):** Exports a probabilistic DTMC over $(z, \text{alive}, \text{esc}_Z, \text{fault}, t)$ parameterized by $(P_{\text{det}}, p_{\text{kill}}, p_{\text{burst}}, p_{\text{esc}})$ and computes exact matrix-exponentiated finite-horizon ($K = 40$ steps = $20\text{ h}$) survival and false-latching probabilities.

**Table 4. Baseline 16-state nominal-supervision truth table ($M_t = 1$, $Z_{i,t-1} = 0$, $A_t = 1$, no persistence timer).**

| $H_{i,t}$ | $Q_{i,t}$ | $T_{i,t}$ | $S_{i,t}$ | $R_{i,t}$ | $Z_{i,t}$ | $\text{Sustain}_{i,t}$ | Architectural Interpretation |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | 0 | 0 | 0 | 0 | 0 | 0 | Quiescent; no targeting cues |
| 0 | 0 | 0 | 1 | 0 | 1 | 0 | Fault shutdown latched |
| 0 | 0 | 1 | 0 | 0 | 0 | 0 | External enable alone insufficient |
| 0 | 0 | 1 | 1 | 0 | 1 | 0 | Fault dominates enable |
| 0 | 1 | 0 | 0 | 0 | 0 | 0 | Density alone insufficient (biofilm/abscess safeguard) |
| 0 | 1 | 0 | 1 | 0 | 1 | 0 | Fault dominates density |
| 0 | 1 | 1 | 0 | 0 | 0 | 0 | Hypoxia missing; release blocked |
| 0 | 1 | 1 | 1 | 0 | 1 | 0 | Fault dominates $Q \wedge T$ |
| 1 | 0 | 0 | 0 | 0 | 0 | 0 | Hypoxia alone insufficient (inflammation safeguard) |
| 1 | 0 | 0 | 1 | 0 | 1 | 0 | Fault dominates hypoxia |
| 1 | 0 | 1 | 0 | 0 | 0 | 0 | Quorum density missing; release blocked |
| 1 | 0 | 1 | 1 | 0 | 1 | 0 | Fault dominates $H \wedge T$ |
| 1 | 1 | 0 | 0 | 0 | 0 | 0 | External enable missing ($R = 1$ only in relaxed autonomous mode with $D = 1$) |
| 1 | 1 | 0 | 1 | 0 | 1 | 0 | Fault dominates $H \wedge Q$ |
| **1** | **1** | **1** | **0** | **1** | **0** | **1** | **Release permitted (sole permissive baseline state)** |
| 1 | 1 | 1 | 1 | 0 | 1 | 0 | Fault overrides full targeting coincidence |

### 3.5 Calibrated Continuous-Time, Stochastic & Dual-Escape ODEs

Each Layer 1 input obeys a leaky Hill transfer function:

$$h(O_2) = \epsilon_H + (1 - \epsilon_H)\frac{K_H^{n_H}}{K_H^{n_H} + O_2^{n_H}}, \qquad q(c) = \epsilon_Q + (1 - \epsilon_Q)\frac{c^{n_Q}}{K_Q^{n_Q} + c^{n_Q}}, \qquad u(\Theta) = \epsilon_T + (1 - \epsilon_T)\frac{\Theta^{n_T}}{K_T^{n_T} + \Theta^{n_T}}$$

where $\Theta = \max(0, \mathcal{T}_{\text{local}} - 37^\circ\text{C})$. Physical reference scales map $K_H = 0.25$ to $\sim 1.5\text{–}2\%\text{ O}_2$ ($\sim 10\text{–}15\text{ mmHg}$) inside hypoxic tumor cores versus $O_2 = 0.90$ in arterial/normoxic organs, $K_Q = 0.50$ to $\sim 10^8\text{ CFU/mL}$ autoinducer threshold, and $K_T = 5.0^\circ\text{C} \equiv 42^\circ\text{C}$ (`TcI42`) with literature-calibrated steepness **$n_T = 8.0$** [12, 25] ($u = 1.06\%$ at $39^\circ\text{C}$, $2.64\%$ at $40^\circ\text{C}$, $50.50\%$ at $42^\circ\text{C}$, and $81.32\%$ at $43^\circ\text{C}$) alongside an **irreducible additive promoter floor** $\epsilon_{\text{out}} = 10^{-3}$:

$$G(O_2, c, \Theta) = \epsilon_{\text{out}} + (1 - \epsilon_{\text{out}})\, h(O_2)\, q(c)\, u(\Theta)$$

Active shutdown $z(t) \in [0, 1]$ obeys a **bistable latching ODE** with degradation $-\delta_z z$ (and Langevin burst noise $\sigma_z\, dW_t$), compared against a **non-latched switch** ($\beta = 0$):

$$dz = \left(k_z (1 - z) \left[ u_{\text{fault}}(t) + \beta \frac{z^{n_z}}{K_z^{n_z} + z^{n_z}} \right] - \delta_z z\right) dt + \sigma_z\, dW_t, \qquad \frac{dz_{\text{nl}}}{dt} = k_z (1 - z_{\text{nl}})\, u_{\text{fault}}(t) - \delta_z z_{\text{nl}}$$

where $u_{\text{fault}}(t) = \min(1, S(t) + (1 - M(t)))$. Intact cells obey a **cooperative Hill repression factor** $f_R(z) = \epsilon_R + (1 - \epsilon_R) K_R^{n_R} / (K_R^{n_R} + z^{n_R})$. Mutagenesis scales with **DNA replication** via $g(A, N_{\text{tot}}) = \mu_{\text{growth}}(A)(1 - N_{\text{tot}}/K_{\text{cap}})$ and per-division escape probability $\lambda_{\text{rep}}$:

$$\frac{dN_{\text{intact}}}{dt} = \big[g(A, N_{\text{tot}}) - \delta(A) - \gamma_Z\, z(t)\big] N_{\text{intact}} - \lambda_{\text{rep}}\max(0, g)\, N_{\text{intact}}$$

$$\frac{dN_{\text{esc}}}{dt} = \lambda_{\text{rep}}\max(0, g)\, N_{\text{intact}} + \big[g(A, N_{\text{tot}}) - \delta(A)\big] N_{\text{esc}}$$

To evaluate independent failure of both containment layers, we also extend this system to a **4-compartment dual-escape ODE** tracking $N_{\text{intact}}$, $N_{\text{esc},Z}$ (kill-switch escaped), $N_{\text{esc},A}$ (passive containment reverted or cross-fed at independent per-division rate $\lambda_A$), and $N_{\text{esc},ZA}$ (double-escape mutants). Placing $\epsilon_{\text{out}}$ outside $f_R(z)$ enforces basal leakage $\ge k_{\text{rel}}\epsilon_{\text{out}}$:

$$r_{\text{intact}}(t) = k_{\text{rel}}\big[\epsilon_{\text{out}} + (1 - \epsilon_{\text{out}})\, h(O_2)\, q(c)\, u(\Theta)\, f_R(z(t))\big], \qquad r_{\text{esc}}(t) = k_{\text{rel}}\, G(O_2, c, \Theta)$$

$$R_{\text{total}}(t) = N_{\text{intact}}(t)\, r_{\text{intact}}(t) + N_{\text{esc}}(t)\, r_{\text{esc}}(t)$$

### 3.6 Systematic Hazard Analysis (FMEA / STPA)

**Table 5. Hazard modes, control-structure blind spots, and required verification responses (FMEA/STPA framing).**

| Edge Case | Representation | Why Boolean Logic Alone Is Insufficient | Required Architectural & Experimental Response |
| :--- | :--- | :--- | :--- |
| Inflammatory or ischemic hypoxia | $H = 1$ outside tumor | $H$ measures oxygen tension, not malignant identity | Enforce spatially targeted $T$; pair with multi-biosensor AND gates [14] |
| Non-target biofilm / abscess | $Q = 1$ in ectopic niche | Cell density does not encode anatomical location | Require $H \wedge Q \wedge T$ coincidence; assay off-target colonization |
| External enable spillover / fever | $T = 1$ outside target | Spillover, hyperthermia, or Bxb1 memory [12] keeps $T=1$ | Use `TcI42` ($K_T \ge 42^\circ\text{C}$, $n_T \approx 8$) [12, 25]; manage CEM43 thermal dose |
| Silent fault & systemic $A_{\text{sys}}$ common-mode failure | $S=0, M=1, A_{\text{sys}}=1$ | Undetected adverse event fails to withdraw *both* $M_t$ and $A_{\text{sys}}(t)$ | Pair with **niche-restricted $A_{\text{niche}}(x)$** [14] to suppress healthy normoxic organs/blood |
| Poorly perfused core PK lag | $M_t \to 0$ / $S_{i,t}$ delayed | Core hypoxia limits $M$ perfusion (premature kill) & delays $S$ rescue | Optimize small-molecule PK penetration; distinguish loss-of-efficacy vs. leaky shutdown |
| Biomass toxicity & acute lytic LPS shock | $R = 0$ yet high $N_{\text{tot}}$ or rapid lysis | Bacterial biomass and LPS debris drive sepsis [4, 5] even without payload | Use **non-lytic Cas9/TA arrest** [13, 28], *msbB* attenuation [5], or `iCAP` encapsulation [15] |
| Single & dual escape mutations | $Z = 1, A = 0$, yet $N_{ZA}$ grows | Mutants break active $Z$ ($\lambda_{\text{rep}}$) and revert/cross-feed $A$ ($\lambda_A$) | Chromosomal integration + dual CRISPR/TA [13, 28] + non-cross-feedable $A$ [30] |
| Finite kill lag & stochastic burst latching | $\tau_{\text{kill}} > 0$, $\sigma_z > 0$ | Low-density $\gamma_Z z_{\text{high}}$ must exceed $\mu_{\text{growth}}-\delta$; bursts cross low $z^*$ | Verify time-to-$10^{-6}$ clearance at low density; harden $z^*$ above burst noise |

---

## 4. Methods

### 4.1 Targeted Literature Synthesis

Thirty-two canonical and recent peer-reviewed studies (2000–2024) covering tumor-targeting bacterial chassis, multi-biosensor tropism, inducible encapsulation, genetic logic compilers, probabilistic model checking, focused ultrasound, and biocontainment were synthesized and numbered strictly in order of first appearance [1–32].

### 4.2 Discrete State-Table, RTL Testbench & PRISM PCTL Verification

All static Boolean tables (`truth_table.csv`, `truth_table_full_128.csv`), 44-state Kripke CTL invariants (`ctl_verification.csv`), 768 combinational + sequential RTL adversarial waveforms (`rtl_testbench.csv`), and PRISM 4.0 DTMC model checking (`safety_interlock.pm`, `pctl_verification.csv`) were executed deterministically in `simulation_v2.py` (Python 3.11.9).

### 4.3 Multi-Seed Matched-Trajectory ABM, Comparators & Sensitivity Sweeps

The spatial benchmark evaluates $N_{\text{seeds}} = 30$ seeds on a $40 \times 40$ grid ($N_{\text{agents}} = 240$, $t \in [0, 99]$; $1\text{ step} = 0.5\text{ h}$, Table 6). True positives (`TP`) count agent-steps releasing inside the tumor circle during the target window $t \in [38, 59]$ prior to fault onset; false positives (`FP`) count releases outside the tumor, before $t = 38$ (lead-in), or at/after fault onset ($t \ge 60$); false negatives (`FN`) count missed tumor-core releases during $t \in [38, 59]$.

**Twelve Evaluated Policies & Published Comparators:** One master trajectory per seed is evaluated across twelve policies (Table 7), incorporating: (i) **`Chien-style (H ∧ A_niche)`** [14], where spatial niche auxotrophy is instantiated on the $40 \times 40$ grid as $A_{\text{niche}}(x_{i,t}) = \mathbb{I}[O_2(x_{i,t}) < 0.35]$ (permissive across both the hypoxic tumor core and hypoxic ectopic inflammatory pockets while suppressing release in normoxic tissues where $O_2 \ge 0.35$), without external $T$ or kill-latching $Z$; (ii) **`Deadman-only (M:1→0 at t=60)`** [27], terminating upon ligand withdrawal without tumor-cue gating; (iii) **`T only`** and **`T ∧ ¬Z`**, ablating Layer 1 endogenous sensors; and (iv) **`Full (Poorly Perfused Core PK Lag)`**, modeling hypoxic core diffusion limitation ($O_2 < 0.15$) via stochastic per-step survival-ligand dropout ($P_{\text{drop},M} = 0.04/\text{step}$) plus a 4-step ($2.0\text{ h}$) stop-inducer delivery lag ($t \ge 64$). $P_{\text{det}}(S)$ is implemented as a one-shot Bernoulli draw per agent at fault onset ($t = 60$); for $\tau_{\text{kill}} > 0$, the non-ideal ABM models a kill-only / lumped clearance-lag actuator (per-step death probability $1 - 2^{-1/\tau_{\text{kill}}}$ with unrepressed release while alive). After any death, quorum sensing $Q_{i,t}$ is recomputed using only **live** neighbors.

**One-Factor & 48-Run Joint Monte Carlo Sweeps:** We run three 15-seed one-factor sweeps (FUS–inflammation distance, lead-in mismatch, sensor noise), compare the hard neighbor cutoff ($\ge 6$ live neighbors within $r=3.0$) against a diffusing 2D autoinducer field calibrated to match baseline tumor-core density (deposit `0.16`, blur $\sigma=1.4$, decay `0.72`, threshold `0.18`), and conduct a **48-run Joint Monte Carlo sweep** sampling six geometric and kinetic parameters simultaneously ($r_{\text{FUS}}, r_{\text{tumor}}, K_Q, N_{\text{agents}}$, hypoxic diffusivity, and $P_{H,Q}$) to compute Spearman rank-order correlations (`ρ`, Figure 3D; `sensitivity_summary.csv`).

**Table 6. Reproducibility parameters for the 2D ABM, ODE solver, and coupled hybrid model.**

| Subsystem | Parameter | Value |
| :--- | :--- | :--- |
| ABM Domain | Grid, agents, steps (0-indexed), seeds, scale | $40 \times 40$, $N=240$, $t \in [0,99]$, $N_{\text{seeds}}=30$, $1\text{ step}=0.5\text{ h}$ |
| Microenvironment | Tumor / inflammatory / modeled FUS | $(25,20),\,r=10$ / $(11,29),\,r=4$ / $(20.5,23),\,r=13.5$; $T$ window $[35, 84]$ |
| Oxygen & `Chien` | Normoxic baseline; Gaussians; noise; $A_{\text{niche}}$ | $0.90$; $0.85\,(\sigma=6.2)$ / $0.80\,(\sigma=2.9)$; $\sigma_{\text{raw}}=0.09$, blur $\sigma=1.2$; $A_{\text{niche}}=\mathbb{I}[O_2<0.35]$ |
| Quorum ($Q$) | Hard neighbor cutoff / calibrated diffusing field | $\ge 6$ **live** neighbors in $r=3.0$ / 2D deposit $0.16$, blur $\sigma=1.4$, decay $0.72$, thresh $0.18$ |
| Target & non-ideal | Target window; fault; flips ($P_H, P_Q$); Core PK Lag | $[38, 59]$; $t=60$; $0.08, 0.05$; $O_2<0.15$: $P_{\text{drop},M}=0.04/\text{step}$, $S$ lag $4$ steps |
| Sweeps | One-factor ($15$ seeds) / Joint MC ($48$ runs) | $d \in \{10.3..17.6\}$, lead $\{0..10\}$, $P_{H,Q} \{0..0.15\}$ / 6D uniform prior |
| ODE Layer 1–3 | $(\epsilon, K, n)$ for $H/Q/T$; $\epsilon_{\text{out}}$; Latch ($k_z, \beta, K_z, n_z, \delta_z, \tau_{\text{kill}}$) | $(0.02,0.25,3)$ / $(0.02,0.50,3.5)$ / $(0.01,5^\circ\text{C},8)$; $\epsilon_{\text{out}}=10^{-3}$; $1.2, 1.6, 0.30/0.50, 4, 0.25, 1.5\text{ h}$ |
| Hybrid Coupled | $N_{\text{seeds}}=20$, $t \in [0, 80]\text{ h}$ ($dt=0.25\text{ h}$); $N_0$; growth; mut.; LPS | $180$ initial dividing cells; FUS $[10, 50]\text{ h}$; fault $20\text{ h}$; $\lambda_Z=2\times 10^{-3},\lambda_A=10^{-3}\text{ div}^{-1}$; bolus $1.0\times$ vs $0.15\times / 4\text{ h}$ |

### 4.4 Continuous-Time, Stochastic & Branching-Process Solvers

Deterministic ODEs were solved over $[0, 120]\text{ h}$ via SciPy's Radau solver (`rtol=1e-8`, `atol=1e-10`). Stochastic false-latching on $z(t)$ at $u_{\text{fault}} = 0$ used 200 Euler–Maruyama trajectories ($dt=0.05\text{ h}$, $\sigma_z = 0.030\text{ h}^{-1/2}$) comparing baseline $z^* = 0.1062$ ($K_z=0.30$) vs. hardened $z^* = 0.2214$ ($K_z=0.50$). On the Fig 4D grid, we overlaid exact finite-time branching-process extinction contours $P_{\text{ext}}(120\text{ h})$. Upper-bound $R_{\text{total}}(t)$ uses sustained core stimulation ($O_2=0.10, c=1.0, \Theta=5.0^\circ\text{C}=K_T$, $G=0.4380$) with $k_{\text{rel}}=1.0\text{ u/(cell}\cdot\text{h)}$; baseline $\lambda_{\text{rep}} = 10^{-4}\text{ div}^{-1}$ represents an accelerated worst-case stress test relative to redundant CRISPR/TA kill switches ($10^{-7}$–$10^{-9}$) [13, 27, 28].

### 4.5 Coupled Spatiotemporal Hybrid Simulation

To eliminate decoupling between discrete ABM agents and 0D ODEs, `simulation_v2.py` (`Part E`) tracks a 20-seed **proliferating, migrating 2D bacterial population** over $t \in [0, 80]\text{ h}$ ($dt = 0.25\text{ h}$, FUS active $t \in [10, 50]\text{ h}$, fault at $t = 20\text{ h}$). Each living bacterium senses local $O_2(x,y)$, a continuously updated 2D autoinducer concentration $c(x,y,t)$ with density crowding, and local FUS heating $\Theta(x,y,t)$; updates its continuous intracellular bistable latch $z_i(t)$ under Langevin burst noise ($\sigma_z = 0.030\text{ h}^{-1/2}$); emits continuous payload at rate $r_i(t)$ (`ε_out = 10^-3`, `n_T = 8.0`); divides according to local spatial auxotrophy $A_{\text{niche}}(x,y) = \mathbb{I}[O_2 < 0.35]$ ($\mu=0.35, \delta=0.05\text{ h}^{-1}$ permissive vs. $\mu=0.05, \delta=0.25\text{ h}^{-1}$ normoxic clearance); undergoes stochastic heritable escape ($\lambda_Z = 2\times 10^{-3}, \lambda_A = 10^{-3}\text{ div}^{-1}$ at cohort scale); and records acute endotoxin release comparing an **acute lytic kill bolus** ($1.0\times$ per killed cell) versus **non-lytic Cas9 arrest** ($0.15\times$ dispersed over $4\text{ h}$).

---

## 5. Results

### 5.1 Matched-trajectory layering, published comparators, PK lag, and Pareto tradeoffs

Ground-truth positive counts (`TP + FN` $= 3087.7$ mean agent-steps) were conserved across all twelve policies (Table 7; Figure 2). **`Chien-style (H ∧ A_niche)`** reduces post-fault releases only modestly vs. `H only` (`6769.9` vs. `6940.0`) because necrotic/inflammatory niches still supply hypoxia (`FDR = 83.29 ± 0.37%`), while **`Deadman-only`** eliminates post-fault releases (`0.0 ± 0.0`) but incurs `11312.3` false positives (`FDR = 78.56 ± 0.90%`, `FPR = 54.09%`) prior to $M$ removal. **`T ∧ ¬Z` ablation** achieves high efficacy ($\text{FNR} = 1.38 \pm 0.62\%$, recall $98.62\%$) and $\text{FDR} = 38.30 \pm 1.78\%$. Adding $H \wedge Q$ (**Full Interlock**) cuts off-target FPs by **$30.4\%$** (`1889.8 → 1315.8`, $\text{FPR} = 6.29 \pm 0.32\%$) while raising $\text{FNR}$ to $27.91 \pm 2.62\%$. Under **`Core PK Lag`**, premature core $M$-dropout slashes efficacy (`TP`: `2225.5 → 991.8`, `FNR = 67.83 ± 3.78%`, plotted directly on Figure 2C) while 4-step $S$-lag permits `120.2 ± 22.8` post-fault releases.

![Multi-seed matched-trajectory computational benchmark](figure2_abm_benchmark.png)  
**Figure 2. Multi-seed matched-trajectory agent-based benchmark ($N = 30$ seeds, live-only $Q$).** (A) Synthetic oxygen landscape with target tumor (solid white), FUS focal spot overlapping the inflammatory pocket (dotted blue), inflammatory pocket (dashed orange), and agents ($t=50$). (B) Mean release events per step with 95% CIs across comparators and PK core lag. (C) Unclipped efficacy ($1 - \text{FNR}$) vs. safety ($1 - \text{FDR}$) Pareto plane showing all twelve policies including `Core PK Lag` ($32.2\%$ recall, $62.1\%$ precision). (D) Stress test across one-shot $P_{\text{det}}(S)$ and kill-lag half-life $\tau_{\text{kill}}$.

**Table 7. Multi-seed matched-trajectory classification metrics ($N = 30$ seeds; $24{,}000$ agent-steps/policy/seed; mean $\pm$ SD; `abm_multiseed_metrics.csv`).**

| Policy Configuration | Mean TP | Mean FP (Out-of-tumor / Lead-in)† | FDR (%) | FPR (%) | FNR (%) | Post-Fault Releases ($t \ge 60$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| $H$ only | $2370.5$ | $12228.1$ ($4552.0 / 296.6$) | $83.77 \pm 0.37$ | $58.48 \pm 2.25$ | $23.21 \pm 2.56$ | $6940.0 \pm 242.9$ |
| Chien-style ($H \wedge A_{\text{niche}}$) | $2332.8$ | $11624.3$ ($4124.3 / 289.8$) | $83.29 \pm 0.37$ | $55.60 \pm 2.43$ | $24.43 \pm 2.77$ | $6769.9 \pm 264.2$ |
| Deadman-only ($M:1\to 0$ at $t=60$) | $3087.7$ | $11312.3$ ($6283.8 / 411.9$) | $78.56 \pm 0.90$ | $54.09 \pm 0.28$ | $0.00 \pm 0.00$ | $0.0 \pm 0.0$ |
| $H \wedge Q$ | $2225.8$ | $11149.0$ ($3952.9 / 276.7$) | $83.36 \pm 0.39$ | $53.32 \pm 2.29$ | $27.90 \pm 2.62$ | $6424.3 \pm 245.9$ |
| $T$ only (FUS alone) | $3044.8$ | $6978.0$ ($2970.7 / 404.6$) | $69.62 \pm 0.84$ | $33.37 \pm 1.03$ | $1.38 \pm 0.62$ | $5088.2 \pm 139.7$ |
| $T \wedge \neg Z$ (FUS + Shutdown ablation) | $3044.8$ | $1889.8$ ($1485.2 / 404.6$) | $38.30 \pm 1.78$ | $9.04 \pm 0.45$ | $1.38 \pm 0.62$ | $0.0 \pm 0.0$ |
| $H \wedge Q \wedge T$ | $2225.5$ | $5246.1$ ($2147.2 / 276.7$) | $70.22 \pm 0.76$ | $25.09 \pm 1.08$ | $27.91 \pm 2.62$ | $3930.3 \pm 157.7$ |
| Autonomous Fallback ($H\wedge Q\wedge(T\vee D)\wedge\neg Z$) | $2225.5$ | $3568.1$ ($1792.5 / 276.7$) | $61.58 \pm 0.92$ | $17.07 \pm 0.93$ | $27.91 \pm 2.62$ | $0.0 \pm 0.0$ |
| Full Interlock ($P_{\text{det}}=1, \tau_{\text{kill}}=0$) | $2225.5$ | $1315.8$ ($1039.1 / 276.7$) | $37.17 \pm 1.41$ | $6.29 \pm 0.32$ | $27.91 \pm 2.62$ | $0.0 \pm 0.0$ |
| Debounced Full ($D, \tau=3$) | $1675.3$ | $979.8$ ($776.9 / 202.9$) | $36.91 \pm 1.60$ | $4.69 \pm 0.28$ | $45.73 \pm 2.24$ | $0.0 \pm 0.0$ |
| Full (Non-Ideal: $P_{\text{det}}=0.85, \tau_{\text{kill}}=3$) | $2225.5$ | $2372.0$ ($1347.7 / 276.7$) | $51.58 \pm 1.82$ | $11.34 \pm 0.70$ | $27.91 \pm 2.62$ | $1056.3 \pm 109.0$ |
| Full (Poorly Perfused Core PK Lag) | $991.8$ | $605.8$ ($347.0 / 161.0$) | $37.87 \pm 3.62$ | $2.90 \pm 0.41$ | $67.83 \pm 3.78$ | $120.2 \pm 22.8$ |

*† Parenthetical values sum exactly to Mean FP only for `T ∧ ¬Z`, `Full Interlock`, and `Debounced Full`. For `Deadman-only` and `Autonomous Fallback`, remaining in-tumor FPs occur prior to $t = 35$; for `Core PK Lag`, `97.8` delayed post-fault in-tumor FPs are omitted; for `H only`, `Chien-style`, `H ∧ Q`, `T only`, `H ∧ Q ∧ T`, and `Non-Ideal Full`, post-fault out-of-tumor releases count in both Out-of-tumor and Post-Fault while post-fault in-tumor FPs are omitted.*

### 5.2 Debounce latency cost, stress tests, one-factor sweeps, and 48-run Joint Monte Carlo

Under steady ectopic hypoxia, debouncing ($D, \tau=3$) attenuates both TPs ($-24.7\%$) and FPs ($-25.5\%$), leaving FDR nearly unchanged ($36.91\%$) while elevating FNR to $45.73 \pm 2.24\%$ (Figure 2C). Imperfect detection ($P_{\text{det}}=0.50$) and kill lag ($\tau_{\text{kill}}=8$ steps) combine to reach $2698.5 \pm 157.8$ post-fault releases (Figure 2D). In the sensitivity sweeps (`sensitivity_summary.csv`, Figure 3), moving the inflammatory pocket outside FUS ($10.3 \to 17.6$ units) lowers Full FDR from $37.68\%$ to $11.07\%$ (Figure 3A); extending lead-in ($0 \to 10$ steps) raises Full FDR from $29.45\%$ to $56.19\%$ (Figure 3B); sensor flip noise ($0.00 \to 0.15$) escalates Debounced FNR from $19.83\%$ to $69.05\%$ (Figure 3C); and calibrated diffusing autoinducer gating matches hard-cutoff FDR ($37.26\%$ vs. $37.25\%$). Across 48 Joint Monte Carlo samples (Figure 3D), tumor radius $r_{\text{tumor}}$ ($\rho_{\text{FDR}} = +0.556$, $\rho_{\text{FNR}} = +0.725$) and FUS focal radius $r_{\text{FUS}}$ ($\rho_{\text{FDR}} = +0.355$) dominate specificity variance, whereas sensor noise $P_{H,Q}$ ($\rho_{\text{FNR}} = +0.558$) dominates recall loss.

![Multi-regime ABM and Joint Monte Carlo sensitivity sweeps](figure3_sensitivity.png)  
**Figure 3. One-factor sensitivity sweeps ($N = 15$ seeds) and 48-run Joint Monte Carlo global sensitivity ($N = 30$ seeds/run).** (A) FDR vs. distance between FUS center and ectopic inflammatory pocket. (B) Full Interlock FDR and FPR vs. lead-in mismatch. (C) Sensor noise rate vs. FNR latency penalty. (D) Spearman rank-order sensitivity (`ρ`) across six jointly sampled parameters.

### 5.3 RTL verification, PRISM PCTL model checking & continuous ODE relaxation

Hardware and probabilistic checks confirm zero-leak digital enforcement and expose quantitative continuous risks (`rtl_testbench.csv`, `pctl_verification.csv`, `ode_summary.csv`, Figure 4):

1. **Verified RTL & PRISM PCTL Bounds:** All `768` combinational checks and four sequential RTL waveforms (`Z_init=1` reset recovery, 0-cycle Mealy shutoff, $\tau=3$ debounce, autonomous fallback) pass with zero post-fault or reset-cycle leakage. Over a $K=40$-step ($20\text{ h}$) PRISM DTMC horizon, ideal detection/kill yields `P=?[end_alive] = 0.0000` (`0.00` viable post-fault steps), whereas Non-Ideal ($P_{\text{det}}=0.85, \tau_{\text{kill}}=3$ steps) yields `0.1501` (`9.27` viable steps) and $0.4\%$ pre-fault $Z$-escape yields `0.0041` (`3.99` steps). Baseline $z^*=0.106$ exhibits a $20\text{ h}$ false-latching probability of **`28.38%`** (rising to **`86.5%`** over $120\text{ h}$ in Langevin trajectories, Figure 4B), which threshold hardening ($z^*=0.221$) cuts to **`0.17%`** ($20\text{ h}$) and **`1.0%`** ($120\text{ h}$).
2. **Bounded normoxia, leakage & calibrated fever rejection (Figure 4A):** At $O_2 = 0.90$, $h(0.90) = 0.0406$; with $\epsilon_{\text{out}} = 10^{-3}$ outside $f_R(z)$, $G_{\text{off}} = 1.0081 \times 10^{-3}$. Thermal cooperativity $n_T=8.0$ holds $39^\circ\text{C}$ and $40^\circ\text{C}$ fever activation to **$1.06\%$** and **$2.64\%$** ($50.50\%$ at $42^\circ\text{C}$, $81.32\%$ at $43^\circ\text{C}$).
3. **Low-density clearance vs. growth:** At $A=1$ ($\mu_{\text{growth}}-\delta = +0.30\text{ h}^{-1}$), $\tau_{\text{kill}}=1.5\text{ h}$ gives a $6.40\text{ h}$ net half-life, whereas $\tau_{\text{kill}}=4.0\text{ h}$ fails to contain growth ($+0.147\text{ h}^{-1}$).
4. **Silent-fault niche containment vs. dual-escape limits (Figure 4C):** Under a silent fault ($S=0, M=1, z=0$), spatial $A_{\text{niche}}=0$ clears $10^5$ ectopic cells below $1$ cell by **$57.4\text{ h}$**. In the plotted 4-compartment dual-escape stress test ($\lambda_A = 10^{-4}\text{ div}^{-1}$, $\lambda_{\text{rep}} = 10^{-4}\text{ div}^{-1}$), double mutants $N_{ZA}$ reach $19.59 > 1$ cells by $t=20\text{ h}$ and expand to $8.571 \times 10^7$ cells by $120\text{ h}$. At lower reversion ($\lambda_A = 10^{-6}\text{ div}^{-1}$), deterministic growth to $8.571 \times 10^7$ cells arises from a sub-1-cell expectation $N_{ZA}(20\text{ h}) = 0.1960 < 1$, whose true emergence risk is governed by the stochastic Poisson probability $1 - e^{-0.1960} = 17.80\%$.
5. **Finite-horizon margin & branching extinction (Figure 4D):** Pre-fault mutants keep $N_{\text{esc}}(120\text{ h}) > 1$ cell down to $\mu_{\text{net}} \approx -0.14\text{ h}^{-1}$ at $\lambda_{\text{rep}} = 10^{-2}\text{ div}^{-1}$, while exact branching-process extinction contours (`P_ext = 0.50, 0.95`) quantify stochastic clearance (`P_ext = 0.075` at $\lambda_{\text{rep}}=10^{-8}, \mu_{\text{net}}=+0.05$).

![Continuous-time biophysical relaxation, stochastic latching, dual escape, and branching extinction](figure4_ode_dynamics.png)  
**Figure 4. Continuous-time relaxation, stochastic false-latching, dual escape, and branching extinction.** (A) Leaky Hill transfer curves ($n_T=8, K_T=5^\circ\text{C}$, $\epsilon_{\text{out}}=10^{-3}$). (B) Bistable latch ($z^*=0.11, z_{\text{high}}=0.88$), cooperative repression ($f_R=0.027$), non-latched comparison ($\beta=0$), and stochastic false-latching (`P_FL = 86.5%` vs. `1.0%` at $z^*=0.22$). (C) Systemic withdrawal ($A_{\text{sys}}: 1 \to 0$), silent-fault niche containment ($S=0, A_{\text{niche}}=0$), and dual-escape $N_{ZA}$ outgrowth ($\lambda_A=10^{-4}$). (D) Escape phase diagram overlaid with exact branching extinction contours.

### 5.4 Coupled spatiotemporal hybrid dynamics: proliferation, noise loss, and endotoxin shock

Running the full circuit inside a proliferating, migrating, autoinducer-diffusing 2D bacterial cohort (`hybrid_coupled_summary.csv`, Table 8, Figure 5) validates key architectural predictions while surfacing quantitative tradeoffs absent from static-agent or 0D models:

- **Burst false-latching erodes spatial therapy (`Kz = 0.30` vs. `0.50`):** In proliferating hypoxic tumors, baseline $K_z = 0.30$ causes `3.4%` pre-fault stochastic false-latching prior to $t = 20\text{ h}$, cutting cumulative intratumoral payload by `13.7%` (`1362.3 ± 116.8` vs. `1577.8 ± 149.0`, or a **`+15.8%`** gain when hardened to $K_z = 0.50$ with `0.0%` false latching).
- **Silent fault $A_{\text{niche}}(x)$ vs. $A_{\text{sys}}$ containment (Figure 5A–C):** When $S=0$ and systemic $A_{\text{sys}}=1$, bacteria colonize both tumor and normoxic bloodstream to `17765.0 ± 106.6` cells (`5373.0 ± 124.4` ectopic payload units). Spatial $A_{\text{niche}}(x)$ restricts survival to hypoxic niches (`476.8 ± 16.8` cells, zero normoxic expansion) without fault detection, though dual escape ($\lambda_Z=2\times 10^{-3}, \lambda_A=10^{-3}\text{ div}^{-1}$) permits variable clonal rebound (`410.6 ± 280.5` cells at $80\text{ h}$).
- **Non-lytic Cas9 arrest curbs acute LPS surge by `11.45×` (Figure 5D):** Actuating a rapid lytic kill switch at $t=20\text{ h}$ drives an acute LPS bolus peak of **`54.5`** relative units/step vs. **`4.76`** under non-lytic CRISPR chromosome cleavage (`11.45×` attenuation).

![Coupled spatiotemporal hybrid simulation](figure5_hybrid_coupled.png)  
**Figure 5. Coupled spatiotemporal hybrid simulation unifying proliferation, continuous Hill leakage, Langevin noise, dual escape, and endotoxin shock ($N = 20$ seeds).** (A) Spatial cumulative $\log_{10}$ payload density under silent fault with systemic $A_{\text{sys}}=1$. (B) Log-scale cumulative intratumoral payload vs. ectopic off-target leakage. (C) Proliferating cell count trajectories showing $A_{\text{sys}}=1$ outgrowth, silent-fault $A_{\text{niche}}(x)$ niche stabilization, dual-escape rebound, and complete active shutdown clearance. (D) Acute LPS endotoxin release surge following shutdown at $t=20\text{ h}$: acute lytic bolus vs. slow non-lytic Cas9 debris.

**Table 8. Coupled spatiotemporal hybrid biophysical simulation summary ($N = 20$ seeds, $t \in [0, 80]\text{ h}$; `hybrid_coupled_summary.csv`).**

| Coupled Configuration | Intratumoral Payload (U) | Ectopic Leakage (U) | Specificity Ratio | Pre-Fault False Latch (%) | Final Cells ($t=80\text{ h}$) | Peak LPS (Lytic vs. Non-Lytic) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| No-$Z$ ($H \wedge Q \wedge T, A_{\text{sys}}=1$) | $40787.1 \pm 2092.6$ | $5456.4 \pm 110.1$ | $7.48$ | $0.0\%$ | $17920.5 \pm 222.1$ | $0.0$ vs. $0.00$ |
| Full ($K_z = 0.30$, Noisy) | $1362.3 \pm 116.8$ | $499.4 \pm 89.7$ | $2.73$ | $3.4\%$ | $0.0 \pm 0.0$ | $50.8$ vs. $4.30$ |
| Full (Hardened $K_z = 0.50$) | $1577.8 \pm 149.0$ | $590.3 \pm 76.5$ | $2.67$ | $0.0\%$ | $0.0 \pm 0.0$ | $54.5$ vs. $4.76$ |
| Silent Fault ($A_{\text{sys}} = 1$) | $39591.6 \pm 1791.2$ | $5373.0 \pm 124.4$ | $7.37$ | $0.0\%$ | $17765.0 \pm 106.6$ | $2.0$ vs. $0.06$ |
| Silent Fault + $A_{\text{niche}}(x)$ | $3955.6 \pm 287.0$ | $3115.7 \pm 119.0$ | $1.27$ | $0.0\%$ | $476.8 \pm 16.8$ | $0.6$ vs. $0.01$ |
| Dual Escape ($\lambda_Z=2\times 10^{-3}, \lambda_A=10^{-3}$) | $2033.5 \pm 306.1$ | $823.0 \pm 375.4$ | $2.47$ | $0.0\%$ | $410.6 \pm 280.5$ | $54.8$ vs. $4.76$ |

---

## 6. Discussion and Conclusion

Combining multi-biosensor essential-gene logic [14] and inducible surface encapsulation [15] with a three-layer shutdown-dominant control contract addresses both unintended payload release and systemic biomass/endotoxin toxicity [4, 5]. Our insulated *E. coli* Nissle 1917 blueprint (Table 3) details how orthogonal split-T7 / `PhlF`-repressed AND/NOT gating, non-lytic CRISPR cleavage [13], `TcI42` ($\sim 42^\circ\text{C}$, $n_T \approx 8$) thermal actuation [12, 25], synthetic `PhlF/AmtR` toggle memory [20, 22], and distinct `P_HIP1`/`P_pepT` promoters can be integrated across ~19.4 kb of non-overlapping chromosomal loci without $\lambda$-repressor or LacI/IPTG collisions. Simultaneously, PRISM PCTL model checking and our 20-seed coupled spatiotemporal hybrid model (Figure 5) demonstrate that circuit safety cannot be verified by Boolean logic alone: burst noise near $z^* = 0.106$ erodes tumor payload (`-13.7%` spatial efficacy; `28.4%`–`86.5%` false-latching risk), core ligand PK lag slashes recall (`FNR = 67.8%`), and lytic kill switches create an `11.45×` acute endotoxin spike relative to non-lytic Cas9 arrest.

Five limitations bound this computational methodology: (1) targeted 32-reference mechanistic synthesis; (2) 2D dimensionless spatial geometry without vascular convection or adaptive host immunity; (3) uncalibrated transcriptional burst noise and accelerated escape rates ($\lambda_{\text{rep}} = 10^{-4}\text{ div}^{-1}$ in ODEs; cohort-scaled in Part E); (4) unvalidated *in vivo* multi-locus metabolic burden across the ~19.4 kb chromosomal stack; and (5) no wet-lab or *in vivo* validation.

Organizing bacterial therapy primitives into a shutdown-dominant interlock—backed by Cello-compatible plus sequential RTL Verilog (`safety_interlock.v`, verified across 768 combinational vectors and reset/Mealy waveforms), CTL + PRISM PCTL model checking (`safety_interlock.pm`), 12-policy ABM ablations, Joint Monte Carlo sweeps, and a coupled proliferating hybrid simulator—establishes a quantitative, machine-checkable specification contract prior to DNA synthesis. Experimental translation will prioritize measuring basal output leakage ($\epsilon_{\text{out}}$), toggle burst noise margins, intratumoral cumate/aTc pharmacokinetics, CEM43 thermal dosing, and multi-generational dual-escape stability in engineered EcN strains.

---

## Declarations

- **Availability of data and materials:** All simulation and verification outputs (`truth_table.csv`, `truth_table_full_128.csv`, `ctl_verification.csv`, `rtl_testbench.csv`, `pctl_verification.csv`, `abm_multiseed_metrics.csv`, `stress_test_summary.csv`, `sensitivity_summary.csv`, `ode_summary.csv`, `hybrid_coupled_summary.csv`) are deterministically generated by `simulation_v2.py`.
- **Software availability:** All source code (`simulation_v2.py`, `make_framework_figure_v2.py`, `build_docx.py`, `safety_interlock.v`, and `safety_interlock.pm`; Python $\ge 3.9$, tested on Python 3.11.9) is openly archived under the MIT License at https://github.com/Swastik-Sri/Cancer (a persistent Zenodo DOI will be minted from the tagged release upon publication).
- **Material availability:** Not applicable; no physical plasmids, bacterial strains, or biological materials were created.
- **Ethics approval and consent to participate:** Not applicable; no human or animal studies were conducted.
- **Funding:** No specific funding was received for this work.
- **Competing interests:** The author declares no competing interests.
- **Author contributions (CRediT):** Swastik Srivastava: Conceptualization, Methodology, Formal analysis, Software, Verification, Visualization, Writing – Original Draft, Writing – Review & Editing.
- **Acknowledgements and AI-use disclosure:** The author thanks the Department of Electrical Engineering at Dayalbagh Educational Institute, Agra, for supporting independent interdisciplinary study. Large language model assistance was used during manuscript preparation for structural editing, code prototyping, and language refinement; the author independently verified all mathematical derivations, biological parts, references, code outputs, and scientific claims.

---

## Appendix A. Two-Part Verilog Specification (`safety_interlock.v`)

```verilog
module safety_interlock_comb #(
    parameter AUTONOMOUS_MODE = 0, // 0 = clinician-gated, 1 = relaxed OR-bypass
    parameter USE_DEBOUNCE    = 0  // 0 = no persistence timer, 1 = conjunctive D_in
)(
    input  wire H, Q, T, D_in, S, M, A, Z_state,
    output wire Z_trig, R, Sustain
);
    wire Z_now, auth_gate;
    assign Z_trig    = S | (~M);
    assign Z_now     = Z_state | Z_trig;
    assign auth_gate = (AUTONOMOUS_MODE == 1) ? (T | D_in) :
                       ((USE_DEBOUNCE == 1)   ? (T & D_in) : T);
    assign R       = H & Q & auth_gate & (~Z_now);
    assign Sustain = R & A;
endmodule

module safety_interlock_rtl #(
    parameter AUTONOMOUS_MODE = 0,
    parameter USE_DEBOUNCE    = 0,
    parameter TAU_DWELL       = 3
)(
    input  wire clk, rst_n, H, Q, T, S, M, A,
    output reg  Z,
    output wire R, Sustain
);
    reg  [3:0] dwell;
    wire       fault_now  = S | (~M);
    wire       Z_next     = (!rst_n) ? fault_now : (Z | fault_now); // gates Mealy output R safely
    wire       hq         = H & Q;
    wire [3:0] dwell_next = (hq & (~Z_next)) ? ((dwell < TAU_DWELL) ? (dwell + 4'd1) : TAU_DWELL) : 4'd0;
    wire       D_int      = (dwell_next >= TAU_DWELL);

    always @(posedge clk) begin
        if (!rst_n) begin
            Z     <= fault_now;
            dwell <= (hq & (~fault_now)) ? 4'd1 : 4'd0;
        end else begin
            Z     <= Z_next;
            dwell <= dwell_next;
        end
    end

    wire auth_gate = (AUTONOMOUS_MODE == 1) ? (T | D_int) :
                     ((USE_DEBOUNCE == 1)   ? (T & D_int) : T);
    assign R       = hq & auth_gate & (~Z_next);
    assign Sustain = R & A;
endmodule
```

---

## References

1. Zhou S, Gravekamp C, Bermudes D, Liu K. Tumour-targeting bacteria engineered to fight cancer. *Nat Rev Cancer*. 2018;18(12):727–743. https://doi.org/10.1038/s41568-018-0070-z
2. Hahn J, Ding S, Im J, Harimoto T, Leong KW, Danino T. Bacterial therapies at the interface of synthetic biology and nanomedicine. *Nat Rev Bioeng*. 2024;2(2):120–135. https://doi.org/10.1038/s44222-023-00119-4
3. Roberts NJ, Zhang L, Janku F, et al. Intratumoral injection of *Clostridium novyi*-NT spores induces antitumor responses. *Sci Transl Med*. 2014;6(249):249ra111. https://doi.org/10.1126/scitranslmed.3008982
4. Janku F, Zhang HH, Pezeshki A, et al. Intratumoral injection of *Clostridium novyi*-NT spores in patients with treatment-refractory advanced solid tumors. *Clin Cancer Res*. 2021;27(1):96–106. https://doi.org/10.1158/1078-0432.CCR-20-2065
5. Toso JF, Gill VJ, Hwu P, et al. Phase I study of the intravenous administration of attenuated *Salmonella typhimurium* to patients with metastatic melanoma. *J Clin Oncol*. 2002;20(1):142–152. https://doi.org/10.1200/JCO.2002.20.1.142
6. Mengesha A, Dubois L, Lambin P, et al. Development of a flexible and potent hypoxia-inducible promoter for tumor-targeted gene expression in attenuated *Salmonella*. *Cancer Biol Ther*. 2006;5(9):1120–1128. https://doi.org/10.4161/cbt.5.9.2951
7. Din MO, Danino T, Prindle A, et al. Synchronized cycles of bacterial lysis for *in vivo* delivery. *Nature*. 2016;536(7614):81–85. https://doi.org/10.1038/nature18930
8. Yazawa K, Fujimori M, Amano J, Kano Y, Taniguchi S. *Bifidobacterium longum* as a delivery system for cancer gene therapy: selective localization and growth in hypoxic tumors. *Cancer Gene Ther*. 2000;7(2):269–274. https://doi.org/10.1038/sj.cgt.7700122
9. Le DT, Brockstedt DG, Nir-Paz R, et al. A live-attenuated *Listeria* vaccine (ANZ-100) and a live-attenuated *Listeria* vaccine expressing mesothelin (CRS-207) for advanced cancers: phase I studies of safety and immune induction. *Clin Cancer Res*. 2012;18(3):858–868. https://doi.org/10.1158/1078-0432.CCR-11-2121
10. Chowdhury S, Castro S, Coker C, Hinchliffe TE, Arpaia N, Danino T. Programmable bacteria induce durable tumor regression and systemic antitumor immunity. *Nat Med*. 2019;25(7):1057–1063. https://doi.org/10.1038/s41591-019-0498-z
11. Gurbatri CR, Lia I, Vincent R, et al. Engineered probiotics for local tumor delivery of checkpoint blockade nanobodies. *Sci Transl Med*. 2020;12(530):eaax0876. https://doi.org/10.1126/scitranslmed.aax0876
12. Abedi MH, Yao MS, Mittelstein DR, et al. Ultrasound-controllable engineered bacteria for cancer immunotherapy. *Nat Commun*. 2022;13:1585. https://doi.org/10.1038/s41467-022-29065-2
13. Rottinghaus AG, Ferreiro A, Fishbein SRS, Dantas G, Moon TS. Genetically stable CRISPR-based kill switches for engineered microbes. *Nat Commun*. 2022;13:672. https://doi.org/10.1038/s41467-022-28163-5
14. Chien T, Harimoto T, Kepecs B, et al. Enhancing the tropism of bacteria via genetically programmed biosensors. *Nat Biomed Eng*. 2022;6(1):94–104. https://doi.org/10.1038/s41551-021-00772-3
15. Harimoto T, Hahn J, Chen YY, et al. A programmable encapsulation system improves delivery of therapeutic bacteria in mice. *Nat Biotechnol*. 2022;40(8):1259–1269. https://doi.org/10.1038/s41587-022-01244-y
16. Leventhal DS, Sokolovska A, Li N, et al. Immunotherapy with engineered bacteria by targeting the STING pathway for anti-tumor immunity. *Nat Commun*. 2020;11:2739. https://doi.org/10.1038/s41467-020-16602-0
17. Anderson JC, Voigt CA, Arkin AP. Environmental signal integration by a modular AND gate. *Mol Syst Biol*. 2007;3:133. https://doi.org/10.1038/msb4100173
18. Tamsir A, Tabor JJ, Voigt CA. Robust multicellular computing using genetically encoded NOR gates and chemical 'wires'. *Nature*. 2011;469(7329):212–215. https://doi.org/10.1038/nature09565
19. Moon TS, Lou C, Tamsir A, Stanton BC, Voigt CA. Genetic programs constructed from layered logic gates in single cells. *Nature*. 2012;491(7423):249–253. https://doi.org/10.1038/nature11516
20. Nielsen AAK, Der BS, Shin J, et al. Genetic circuit design automation. *Science*. 2016;352(6281):aac7341. https://doi.org/10.1126/science.aac7341
21. Jones TS, Oliveira SMD, Myers CJ, Voigt CA, Densmore D. Genetic circuit design automation with Cello 2.0. *Nat Protoc*. 2022;17(4):1097–1113. https://doi.org/10.1038/s41596-021-00675-2
22. Gardner TS, Cantor CR, Collins JJ. Construction of a genetic toggle switch in *Escherichia coli*. *Nature*. 2000;403(6767):339–342. https://doi.org/10.1038/35002131
23. Riglar DT, Giessen TW, Baym M, et al. Engineered bacteria can function in the mammalian gut long-term as live diagnostics of inflammation. *Nat Biotechnol*. 2017;35(7):653–658. https://doi.org/10.1038/nbt.3879
24. You L, Cox RS, Weiss R, Arnold FH. Programmed population control by cell–cell communication and regulated killing. *Nature*. 2004;428(6985):868–871. https://doi.org/10.1038/nature02491
25. Piraner DI, Abedi MH, Moser BA, Lee-Gosselin A, Shapiro MG. Tunable thermal bioswitches for *in vivo* control of microbial therapeutics. *Nat Chem Biol*. 2017;13(1):75–80. https://doi.org/10.1038/nchembio.2233
26. Chen Y, Du M, Yuan Z, Chen Z, Yan F. Spatiotemporal control of engineered bacteria to express interferon-$\gamma$ by focused ultrasound for tumor immunotherapy. *Nat Commun*. 2022;13:4468. https://doi.org/10.1038/s41467-022-31932-x
27. Chan CTY, Lee JW, Cameron DE, Bashor CJ, Collins JJ. 'Deadman' and 'Passcode' microbial kill switches for bacterial containment. *Nat Chem Biol*. 2016;12(2):82–86. https://doi.org/10.1038/nchembio.1979
28. Stirling F, Bitzan L, O'Keefe S, et al. Rational design of evolutionarily stable microbial kill switches. *Mol Cell*. 2017;68(4):686–697.e3. https://doi.org/10.1016/j.molcel.2017.10.033
29. Gallagher RR, Patel JR, Interiano AL, Rovner AJ, Isaacs FJ. Multilayered genetic safeguards limit growth of microorganisms to defined environments. *Nucleic Acids Res*. 2015;43(3):1945–1954. https://doi.org/10.1093/nar/gku1378
30. Mandell DJ, Lajoie MJ, Mee MT, et al. Biocontainment of genetically modified organisms by synthetic protein design. *Nature*. 2015;518(7537):55–60. https://doi.org/10.1038/nature14121
31. Stirling F, Silver PA. Controlling the implementation of transgenic microbes: are we ready for what synthetic biology has to offer? *Mol Cell*. 2020;78(4):614–623. https://doi.org/10.1016/j.molcel.2020.03.034
32. Kwiatkowska M, Norman G, Parker D. PRISM 4.0: verification of probabilistic real-time systems. In: *Computer Aided Verification (CAV 2011)*. Lecture Notes in Computer Science, vol. 6806. Springer; 2011:585–591. https://doi.org/10.1007/978-3-642-22110-1_47
