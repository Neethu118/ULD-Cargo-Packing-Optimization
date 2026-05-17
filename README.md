# ULD Cargo Packing Optimization

> A comparative study of **Constraint Satisfaction (CSP)**, **Deep Q-Networks (DQN)**, and a **CSP+DQN Hybrid** for solving the 3D Air Cargo Unit Load Device packing problem.

---

## Overview

Air cargo Unit Load Device (ULD) packing is a constrained **three-dimensional bin packing problem (3D-BPP)**. The goal is to assign packages to ULDs (standardized aircraft containers) while respecting physical, orientational, and weight constraints — minimizing a cost function that penalizes:

- **Delay costs** from leaving economy packages off the flight
- **Spreading penalties** when priority packages are fragmented across multiple ULDs

This project implements and benchmarks three AI-based solvers on a real FedEx cargo dataset across five problem instances of increasing scale, all grounded in an 18-constraint MILP formulation.

---

## Solvers


| Solver | Approach | Key Idea |
|--------|----------|----------|
| **CSP** | Constraint Satisfaction + Backtracking | Priority-first variable ordering with extreme-point placement |
| **DQN** | Deep Q-Network (Reinforcement Learning) | Learns package-to-ULD assignment with feasibility-based action masking |
| **Hybrid** | CSP → DQN Sequential Pipeline | CSP solves first; DQN handles residual unplaced packages |

---

## Results

Five cases of increasing scale (17 to 70 packages, 2–3 ULDs, K=40):

| Case | Packages / ULDs | CSP Cost | DQN Cost | Hybrid Cost |
|------|----------------|----------|----------|-------------|
| 1 | 40 / 2 | **40** | 188 | **40** |
| 2 | 60 / 3 | **40** | 120 | **40** |
| 3 | 17 / 2 | **40** | 80 | **40** |
| 4 | 45 / 2 | **40** | 145 | **40** |
| 5 | 70 / 3 | **332** | 612 | **332** |

**Key findings:**
- CSP achieves the lowest cost in all five cases despite never completing its search within the 120-second time limit
- DQN places most packages successfully but spreads priority cargo across more ULDs, increasing cost
- The hybrid matches CSP exactly — in Cases 1–4, CSP packs everything, leaving nothing for DQN; in Case 5, the residual packages cannot fit in remaining space regardless of strategy

![CSP packing visualization](assets/csp.gif)

---

## Repository Structure

```
uld-cargo-packing/
│
├── README.md
├── requirements.txt
│
├── data/
│   ├── data_readme.md          # File format spec + source credit
│   ├── case1.txt
│   ├── case2.txt
│   ├── case3.txt
│   ├── case4.txt
│   └── case5.txt

├── src/         
│   ├── models.py
│   ├── data_loader.py
│   ├── constraints.py
│   ├── extreme_point.py
│   └── visualizer.py
│
├── notebooks/
|   ├── case1.ipynb
|   ├── case2.ipynb
|   ├── case3.ipynb
|   ├── case4.ipynb
│   └── case5.ipynb 
| 
│
└── report/
    └── uld_packing_report.pdf
```
---

## Problem Formulation

The optimization objective minimizes:

```
min  Σ(zₚ · costₚ)  +  K · Σ(sᵤ)
      unpacked           ULDs with
      economy pkgs       priority cargo
```

Subject to **18 constraints** covering:
- Package assignment (each package goes to exactly one ULD or is left unpacked)
- Priority packages **must always** be packed
- Weight capacity limits per ULD
- Boundary constraints (packages must fit within ULD dimensions)
- Non-overlap constraints (no two packages can occupy the same space)
- Orientation selection (up to 6 axis-aligned orientations per package)

---

## Methodology

### CSP Solver
- Formulated as a CSP triplet `(X, D, C)` where each variable represents a package placement
- **Variable ordering:** Priority packages first (fail-first principle), then economy — both sorted by decreasing volume
- **Candidate positions:** Generated via the [Extreme Point heuristic (Crainic et al., 2008)](https://pubsonline.informs.org/doi/10.1287/ijoc.1070.0247), which maintains a finite set of geometrically valid insertion points
- **Anytime behavior:** Returns the best feasible solution found within a 120-second time limit

### DQN Agent
- MDP formulation: state = voxel occupancy grids + package features + episode progress
- **Action space:** `(package, ULD)` assignment pairs — geometry delegated to the extreme-point heuristic
- **Action masking:** Invalid actions (weight violations, no feasible geometry) set to `-∞` before argmax
- **Reward shaping:** Volumetric efficiency bonus + priority placement bonus + terminal penalties for unpacked priority packages and fragmented priority ULDs
- Trained from scratch per case for **200,000 environment steps**

### Hybrid Solver
- Phase 1: CSP runs for up to 120 seconds, producing a partial solution
- Phase 2: DQN (warm-started from standalone checkpoint) fine-tuned for 100,000 steps on residual packages
- CSP placements are **immutable** — DQN only acts on what CSP could not place

---

## Usage

### Running on Google Colab

1. Upload the notebook and your data file to Colab
2. Install dependencies:
   ```
   pip install stable-baselines3 gymnasium plotly
   ```
3. In **Cell 2**, set the path to your data file:
   ```python
   INPUT_FILE = "case2.txt"   # change this to your file
   ```
4. Run all cells in order

To switch between cases, just change `INPUT_FILE` and re-run from Cell 2 onwards.

### Running on your own data

Format your data file the same way as the case files — see [`data/README.md`](data/README.md) for the exact format. Then replace `"case2.txt"` in Cell 2 with your filename.

---

## Dependencies

```
stable-baselines3
gymnasium
plotly
torch
numpy
matplotlib
imageio
```

Install with:
```bash
pip install stable-baselines3 gymnasium plotly matplotlib imageio
```

PyTorch is a dependency of Stable Baselines 3 and will be installed automatically. GPU acceleration is used automatically if available (tested on Colab T4).

---

### Dataset

The FedEx cargo dataset is publicly available:
```
https://github.com/ShubhamAggarwal6105/Fed-Ex-Mid/blob/main/input.txt
```

It specifies 6 ULDs of varying dimensions and weight limits, along with a pool of priority and economy packages each with defined dimensions, weight, type, and delay cost.

---

## Key Findings

1. **CSP dominates** within a fixed time budget. Priority-first ordering with extreme-point placement finds good solutions early, packing all packages in 4 of 5 cases.

2. **DQN is feasible but costly.** The agent reliably satisfies priority constraints but fails to consolidate priority cargo — a reward design challenge, not a fundamental RL limitation.

3. **The Hybrid adds no value** here because: (a) CSP exhausts available space within its time limit, and (b) the DQN agent faces near-full ULD states it was never trained on (distributional mismatch).

4. **Scalability is the open problem.** All three approaches degrade as instance size grows. Case 5 (70 packages) is where CSP first fails to pack everything and the DQN cost gap widens most sharply.

---

## Future Work

- **Residual-specific DQN:** Train a dedicated agent on states generated by the CSP solver, rather than fine-tuning a full-problem agent
- **Improved reward shaping:** A terminal penalty directly proportional to the priority spreading cost (rather than a flat per-ULD penalty)
- **Curriculum learning:** Train the DQN on small instances first, then progressively larger ones
- **Double / Dueling DQN:** Better value estimation to capture long-range consequences of early placement decisions
- **Multi-agent formulations:** Separate agents per ULD to improve scalability

---

## Citation

If you use this code or findings in your work, please cite:

```bibtex
@article{saju2025uld,
  title   = {ULD Cargo Packing Optimization: A Comparative Study of Constraint Satisfaction,
             Deep Q-Networks, and Hybrid Approaches},
  author  = {Saju, Nafsa and D, Neethu},
  year    = {2026},
  school  = {IISER Thiruvananthapuram}
}
```

---

## References

1. M. Koch, "An optimisation and forecast framework for ULD packing in the air cargo supply chain," 2018.
2. D. Pisinger and M. Sigurd, "The two-dimensional bin packing problem with variable bin sizes and costs," *Discrete Optimization*, 2005.
3. N. Dahmani et al., "Reinforcement learning based intelligent optimisation for bin packing problems: A review," *Array*, 2025.
4. S. Böhm et al., "Comparing heuristics, constraint optimization, and reinforcement learning for an industrial 2D packing problem," *arXiv:2110.14535*, 2021.
5. T. G. Crainic, G. Perboli, and R. Tadei, "Extreme point-based heuristics for three-dimensional bin packing," *INFORMS Journal on Computing*, 2008.
6. R. Verma et al., "A generalized reinforcement learning algorithm for online 3D bin-packing," 2020.

---

## Authors

**Neethu D** · School of Data Science, IISER Thiruvananthapuram · [neethu23@iisertvm.ac.in](mailto:neethu23@iisertvm.ac.in)
**Nafsa Saju** · School of Mathematics, IISER Thiruvananthapuram · [nafsa23@iisertvm.ac.in](mailto:nafsa23@iisertvm.ac.in)


---
