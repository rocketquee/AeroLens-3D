[Español](../03-physics-model.md) | [English](./03-physics-model.md)

# 03 — Physics Model & Scientific Honesty

> [!WARNING]
> **No real-time CFD or confidential maps:** real Formula 1 aerodynamic maps ($C_L$, $C_D$, surface pressure coefficients $C_p$, ride-height sensitivity, and aero balance) are confidential team intellectual property. AeroLens Desktop uses documented parametric approximations and **does not** claim to reproduce exact team forces.

## Strict Separation: Real vs. Estimated

| Category | Channel / Quantity | Origin | Classification | Role in AeroLens Desktop |
| :--- | :--- | :--- | :--- | :--- |
| Input | `speed` (km/h) | FastF1 feed | `Real` | Base flow velocity, conceptual $q$, Pit Wall |
| Input | `rpm` (rev/min) | FastF1 feed | `Real` | Pit Wall readout & power-unit context |
| Input | `gear` (0–8) | FastF1 feed | `Real` | Pit Wall readout (`0` = neutral) |
| Input | `throttle` (0–100 %) | FastF1 feed | `Real` | Power demand & `aero_mode` heuristic |
| Input | `brake` (0 / 1) | FastF1 feed | `Real` | Visual wake perturbation & Pit Wall indicator |
| Input | Lap/sector times (s) | Official timing feed | `Real` | `lap_time_s` & `Δt` comparison reference |
| Derived | `dist` (m) | Integration / FastF1 feed | `Derived from real` | Common spatial axis to align two laps |
| Visual output | Streamline speed/deflection | Parametric GLSL shader | `Estimated / Visual` | Intuitive depiction of relative airflow |
| Visual output | Relative pressure maps (wings/floor/diffuser) | Normalized `[0, 1]` scalar | `Estimated / Visual` | Qualitative low/high pressure zones |
| Conceptual output | Conceptual $C_L$, $C_D$ & balance indices | Simplified parametric model | `Estimated` | Drag vs. downforce trade-off across modes |
| Heuristic | `aero_mode` (`"straight"` \| `"corner"`) | Rule on `speed`/`throttle`/`brake` | `Estimated (heuristic)` | Drives low-drag vs. high-downforce visuals |

> [!NOTE]
> **2026 F1 regulations (50/50 ICE/electric):** exact instantaneous thermal vs. electric power split (MGU-K, battery SoC, deployment/harvesting) is not published in public telemetry. This application **does not invent internal battery channels**; the split is observed only indirectly through real `speed`, `throttle`, `rpm`, and `gear` traces.

<details>
<summary>Conceptual parametric formulation (visual scaling)</summary>

Classical physical relations are used strictly for **coherent scaling**, never as certified force prediction:

1. **Relative dynamic pressure:**
   $$q = \frac{1}{2} \rho v^2$$
   where $v = \text{speed} / 3.6$ (`m/s`) and $\rho$ is a configurable reference air density (ISA sea-level constant).

2. **2026 active aerodynamic regimes:**
   - **`straight` (low drag):** lower conceptual wing incidence illustrating reduced drag (lower $C_D$) and reduced load (lower $C_L$) on straights.
   - **`corner` (high downforce):** higher conceptual incidence illustrating stronger flow deflection and higher relative load under braking and cornering.
   - When public feeds lack actuator state, the pipeline assigns `aero_mode` with a transparent heuristic and the UI exposes a manual override for educational inspection.

3. **Braking visual effect (`brake = 1`):** modulates visual dispersion in the wake and highlights the front-wing region qualitatively to suggest longitudinal load transfer.

</details>

<details>
<summary>Explicit assumptions and limitations</summary>

| Assumption / Limitation | Implication |
| :--- | :--- |
| Idealized, incompressible flow | No transient effects, shed vortices, true boundary-layer separation, or aeroelasticity |
| No crosswind or yaw | Freestream velocity vector is assumed parallel to the car longitudinal axis |
| No dirty air (wake) | Each lap is visualized as if the car were running in clean air |
| Generic `.glb` geometry | Relative maps project onto semantic regions, not a calibrated CFD mesh |
| Relative, non-absolute scales | Never reports Newtons or kgf attributable to any real team |

</details>
