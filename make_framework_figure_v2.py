"""
Generate Figure 1: Three-layer safety-interlock architecture diagram.
Outputs: figure1_architecture.png (300 DPI) and figure1_architecture.svg
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


def draw_box(ax, x, y, w, h, title, subtitle="", facecolor="#FFFFFF",
             edgecolor="#2C3E50", lw=1.4, title_size=9.5, sub_size=7.6,
             title_color="#1A252F", sub_color="#34495E", ls="-"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.06",
        facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, linestyle=ls,
        zorder=3
    )
    ax.add_patch(patch)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + h * 0.28, subtitle, ha="center", va="center",
                fontsize=sub_size, color=sub_color, zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)
    return patch


def draw_arrow(ax, x1, y1, x2, y2, color="#2C3E50", lw=1.4, ls="-",
               rad=0.0, label="", lx=None, ly=None, label_color="#2C3E50",
               lsize=7.5):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=6,head_width=3.5",
        connectionstyle=f"arc3,rad={rad}",
        color=color, linewidth=lw, linestyle=ls, zorder=2.5
    )
    ax.add_patch(arr)
    if label:
        tx = lx if lx is not None else (x1 + x2) / 2
        ty = ly if ly is not None else (y1 + y2) / 2
        ax.text(tx, ty, label, ha="center", va="center", fontsize=lsize,
                color=label_color, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.88),
                zorder=5)


def make_figure1():
    fig, ax = plt.subplots(figsize=(11.2, 6.4), dpi=300)
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 6.4)
    ax.axis("off")

    # Background layer bands
    # Layer 1
    l1 = FancyBboxPatch((0.25, 3.25), 7.65, 2.75,
                        boxstyle="round,pad=0.02,rounding_size=0.10",
                        facecolor="#EAF3FB", edgecolor="#2E6DA4", linewidth=1.3, zorder=1)
    ax.add_patch(l1)
    ax.text(0.45, 5.78, "LAYER 1  |  Targeting & Authorization",
            fontsize=9.5, fontweight="bold", color="#1F4E79", va="center", zorder=2)

    # Layer 2
    l2 = FancyBboxPatch((0.25, 0.40), 7.65, 2.45,
                        boxstyle="round,pad=0.02,rounding_size=0.10",
                        facecolor="#FDF0EE", edgecolor="#B03A2E", linewidth=1.3, zorder=1)
    ax.add_patch(l2)
    ax.text(0.45, 2.63, "LAYER 2  |  Active Latched Safety Supervision",
            fontsize=9.5, fontweight="bold", color="#922B21", va="center", zorder=2)

    # Layer 3
    l3 = FancyBboxPatch((8.20, 0.40), 2.75, 5.60,
                        boxstyle="round,pad=0.02,rounding_size=0.10",
                        facecolor="#EDF7F1", edgecolor="#1E8449", linewidth=1.3, zorder=1)
    ax.add_patch(l3)
    ax.text(9.575, 5.78, "LAYER 3  |  Actuation &\nOrthogonal Containment",
            fontsize=9.0, fontweight="bold", color="#145A32",
            ha="center", va="center", zorder=2)

    # Layer 1 inputs
    draw_box(ax, 0.55, 4.92, 1.80, 0.62, r"$H_{i,t}$  Hypoxia",
             r"$O_2 < K_H$ (HIP-1 / FNR)", edgecolor="#2E6DA4", title_size=8.8)
    draw_box(ax, 0.55, 4.10, 1.80, 0.62, r"$Q_{i,t}$  Local Density",
             r"$c > K_Q$ (Quorum cue)", edgecolor="#2E6DA4", title_size=8.5)
    draw_box(ax, 0.55, 3.38, 1.80, 0.56, r"$T(x_i,t)$ External Enable",
             "FUS / clinician gate", edgecolor="#1F618D", facecolor="#F4FAFF", title_size=7.9)

    # H · Q AND gate
    draw_box(ax, 2.85, 4.46, 1.15, 0.72, "AND", r"$H_{i,t}\cdot Q_{i,t}$",
             facecolor="#D6EAF8", edgecolor="#1F4E79")

    # Optional Persistence Debounce Filter (C1-FFL)
    draw_box(ax, 4.40, 4.46, 1.45, 0.72, r"$D_{i,t}$  Debounce",
             r"C1-FFL dwell $\tau$" + "\n(resets on 0)",
             facecolor="#EBF5FB", edgecolor="#2E6DA4", ls="--", lw=1.2)

    # Relaxed Autonomous OR-bypass annotation box
    draw_box(ax, 4.40, 3.40, 1.45, 0.56, "Relaxed Mode",
             r"OR: $(T + D)$ only",
             facecolor="#FEF9E7", edgecolor="#B7950B", ls=":", lw=1.2,
             title_size=7.6, sub_size=6.8, title_color="#7D6608", sub_color="#7D6608")

    # Master Release AND Gate
    draw_box(ax, 6.25, 3.92, 1.40, 1.15, "Release\nAND Gate",
             r"$R_{i,t} = H\cdot Q\cdot T\cdot \bar{Z}$",
             facecolor="#D4E6F1", edgecolor="#154360", lw=1.6, title_size=9.2, sub_size=7.0)

    # Layer 1 arrows
    draw_arrow(ax, 2.35, 5.23, 2.85, 4.95, "#1F4E79")
    draw_arrow(ax, 2.35, 4.41, 2.85, 4.68, "#1F4E79")
    draw_arrow(ax, 4.00, 4.82, 4.40, 4.82, "#2E6DA4")
    draw_arrow(ax, 5.85, 4.82, 6.25, 4.72, "#2E6DA4", ls="--",
               label="opt.", lx=6.05, ly=5.03, label_color="#2E6DA4", lsize=6.8)
    # Direct bypass from H·Q to Release AND (no-persistence-timer baseline)
    draw_arrow(ax, 3.42, 5.18, 6.60, 5.07, "#1F4E79", rad=-0.20,
               label="no persistence timer (baseline)", lx=5.05, ly=5.47, lsize=7.0)
    # T to Release AND
    draw_arrow(ax, 2.35, 3.66, 6.25, 4.18, "#1F618D", rad=-0.10,
               label=r"$T$", lx=3.75, ly=3.95, label_color="#1F618D")
    # Optional relaxed OR-bypass: receives BOTH D and T, outputs to Release AND Gate
    draw_arrow(ax, 5.125, 4.46, 5.125, 3.96, "#B7950B", ls=":", lw=1.3)
    draw_arrow(ax, 2.35, 3.55, 4.40, 3.55, "#B7950B", ls=":", lw=1.3,
               label=r"$T$ (opt.)", lx=3.35, ly=3.42, label_color="#7D6608", lsize=6.5)
    draw_arrow(ax, 5.85, 3.68, 6.25, 4.02, "#B7950B", ls=":", lw=1.3,
               label="alt.", lx=6.02, ly=3.74, label_color="#7D6608", lsize=6.5)

    # Layer 2 inputs
    draw_box(ax, 0.55, 1.65, 1.95, 0.65, r"$S_{i,t}$  Active Fault",
             "Fault-high (safe = 0)", edgecolor="#B03A2E")
    draw_box(ax, 0.55, 0.72, 1.95, 0.65, r"$M_t$  Permissive Cue",
             "Survival-high (safe = 1)", edgecolor="#B03A2E")

    # NOT gate for M
    draw_box(ax, 2.95, 0.78, 0.85, 0.53, "NOT", r"$\bar{M}_t$",
             facecolor="#FADBD8", edgecolor="#922B21")

    # OR gate
    draw_box(ax, 4.20, 1.15, 1.10, 0.76, "OR", r"$S + \bar{M}$",
             facecolor="#F5B7B1", edgecolor="#922B21")

    # Latch Z
    draw_box(ax, 5.75, 1.05, 1.90, 0.96, r"Latched Shutdown $Z_{i,t}$",
             r"$Z_{i,t} = Z_{i,t-1} + S_{i,t} + \bar{M}_t$" + "\n" + r"($Z_{i,0}=S_{i,0}+\bar{M}_0$)",
             facecolor="#F1948A", edgecolor="#78281F", lw=1.6,
             title_size=8.6, sub_size=6.9, title_color="#4A1713", sub_color="#4A1713")

    # Layer 2 arrows
    draw_arrow(ax, 2.50, 1.97, 4.20, 1.68, "#922B21")
    draw_arrow(ax, 2.50, 1.04, 2.95, 1.04, "#922B21")
    draw_arrow(ax, 3.80, 1.04, 4.20, 1.38, "#922B21")
    draw_arrow(ax, 5.30, 1.53, 5.75, 1.53, "#78281F")

    # Self-latch feedback loop on Z
    draw_arrow(ax, 6.95, 1.05, 6.45, 1.05, "#78281F", rad=-0.75, lw=1.2,
               label=r"$Z_{i,t-1}$ latch", lx=6.70, ly=0.60, label_color="#78281F", lsize=7.0)

    # Shutdown dominance inverter arrow up to Layer 1 Release AND
    draw_arrow(ax, 6.95, 2.01, 6.95, 3.92, "#922B21", lw=1.9,
               label=r"$\bar{Z}_{i,t}$ (override)", lx=6.95, ly=3.05,
               label_color="#922B21", lsize=7.5)

    # Layer 3 contents
    # Payload expression box
    draw_box(ax, 8.48, 4.02, 2.19, 0.95, r"Transcriptional Output",
             r"$R_{i,t} \in \{0,1\}$ (discrete)" + "\n" + r"$r\propto \epsilon_{\mathrm{out}}+(1{-}\epsilon_{\mathrm{out}})hqu\,f_R(z)$",
             facecolor="#FFFFFF", edgecolor="#1E8449", lw=1.3,
             title_size=8.6, sub_size=6.1, title_color="#145A32")

    # Orthogonal passive containment A
    draw_box(ax, 8.48, 2.58, 2.19, 1.00, r"Passive Containment $A$",
             "Permissive-high (1=nutrient)\n" + r"$A{=}0$: $\mu_{\mathrm{growth}} < \delta$" + "\n(bounds $N_{\mathrm{esc}}$)",
             facecolor="#D4EFDF", edgecolor="#145A32", lw=1.5,
             title_size=8.5, sub_size=6.7, title_color="#0B3B21")

    # Active kill-switch actuator
    draw_box(ax, 8.48, 1.05, 2.19, 0.96, "Active Kill-Switch\nActuator",
             r"Toxin–antitoxin / CRISPR" + "\n" + r"$\gamma_Z = \ln 2 / \tau_{\mathrm{kill}}$",
             facecolor="#FADBD8", edgecolor="#922B21", lw=1.4,
             title_size=8.3, sub_size=6.9, title_color="#641E16")

    # Arrows into Layer 3
    draw_arrow(ax, 7.65, 4.50, 8.48, 4.50, "#154360", lw=1.6,
               label=r"$R_{i,t}$", lx=8.06, ly=4.72, label_color="#154360")
    draw_arrow(ax, 7.65, 1.53, 8.48, 1.53, "#78281F", lw=1.6,
               label=r"$Z_{i,t}$", lx=8.06, ly=1.75, label_color="#78281F")

    # Vertical interaction arrow inside Layer 3: A constrains sustained biomass/output
    draw_arrow(ax, 9.575, 3.58, 9.575, 4.02, "#145A32", lw=1.4, ls="--",
               label="viability gate", lx=9.575, ly=3.80, label_color="#145A32", lsize=6.5)

    # Bottom invariant banner
    ax.text(5.60, 0.16,
            r"Strict Invariants:   (1) Mutual Exclusion: $R_{i,t}\cdot Z_{i,t} = 0$     |     "
            r"(2) Monotonic Latching: $Z_{i,t-1}=1 \Rightarrow Z_{i,t}=1,\; R_{i,t}=0$     |     "
            r"(3) Strict Clearance: $\mu_{\mathrm{growth}}(A{=}0) - \delta(0) < 0$",
            ha="center", va="center", fontsize=8.0, color="#1C2833", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc="#F2F4F4", ec="#ABB2B9", lw=0.9))

    ax.set_title("Three-Layer Safety-Interlock Architecture for Tumor-Targeting Bacterial Therapeutics",
                 fontsize=12.0, fontweight="bold", color="#1A252F", pad=8)

    plt.tight_layout()
    fig.savefig("figure1_architecture.png", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig("figure1_architecture.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved figure1_architecture.png and figure1_architecture.svg")


if __name__ == "__main__":
    make_figure1()
