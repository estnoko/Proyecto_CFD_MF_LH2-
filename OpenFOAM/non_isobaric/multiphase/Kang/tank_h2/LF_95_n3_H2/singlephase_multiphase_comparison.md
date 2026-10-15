# Model Comparison & 1-D Wall Model Description for LH2 Cryogenic Storage Simulation

This document provides a detailed description of the model comparison between the multiphase Eulerian model and the single-phase model with a 1-D transient wall conduction model, implemented for the evaporation of liquid hydrogen (LH2) in a storage tank with a Liquid Fill (LF) level of 95%.

---

## 1. Multiphase vs. Single-Phase Comparison Setup

The comparison targets a high fill level ($LF = 95\%$) cryogenic hydrogen storage tank under non-isobaric conditions:

*   **Multiphase Model (`chtMultiRegionTwoPhaseEulerFoam`):**
    *   Fully resolves both the liquid and gas/vapor phases in the `cryogen` region using an Eulerian-Eulerian two-phase formulation.
    *   Models conjugate heat transfer (CHT) within the solid container walls (`solid` region).
    *   Captures 2-D natural convection, thermal stratification in both phases, and detailed local interfacial phase change.
    *   Highly accurate but computationally expensive due to the need to solve two-phase Navier-Stokes equations and resolve small interfacial scales.
*   **Single-Phase Model (`buoyantBoussinesqPvapFoam`):**
    *   Restricts the fluid dynamics domain to the vapor/gas phase only.
    *   Models the liquid phase using lumped parameters or assuming saturation conditions, with evaporation computed via interface energy balance.
    *   Integrates a customized **1-D Transient Wall Thermal Model** for the dry wall and roof areas to account for heat conduction in the tank wall without resolving a 2-D/3-D solid mesh.
    *   Saves massive computational resources (often orders of magnitude faster) while attempting to match the key bulk results (pressure rise, average temperatures, and boil-off rate).

---

## 2. 1-D Wall Conduction Model in the Single-Phase Code

To represent the heat ingress through the container walls in the single-phase solver, a 1-D transient heat conduction model is implemented in [buoyantBoussinesqPimpleFoam.C](file:///home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/solvers/buoyantBoussinesqPvapFoam/buoyantBoussinesqPimpleFoam.C#L522-L600).

### Mathematical Formulation
The wall solid thermal state is governed by the 1-D transient conduction equation:
$$\frac{\partial T}{\partial t} = \alpha_w \frac{\partial^2 T}{\partial z^2}$$
where the thermal diffusivity of the wall is $\alpha_w = \frac{k_w}{\rho_w C_{p,w}}$.

*   **Wall Material (Stainless Steel):**
    *   Density: $\rho_w = 7900.0 \text{ kg/m}^3$
    *   Specific Heat: $C_{p,w} = 500.0 \text{ J/(kg K)}$
    *   Thermal Conductivity: $k_w = 16.2 \text{ W/(m K)}$
    *   Wall Thickness: $L_w = 0.021 \text{ m}$ (21 mm)

### Discretization and Grid
The wall thickness is discretized using a 1-D grid with $M = 4$ divisions, yielding 5 temperature nodes ($T_0$ to $T_4$):
*   **Node 0 ($T_0$):** Outer surface exposed to ambient air.
*   **Nodes 1, 2, 3 ($T_1, T_2, T_3$):** Internal solid wall nodes.
*   **Node 4 ($T_4$):** Inner surface exposed to the cryogenic vapor.
*   **Node spacing:** $\Delta x = \frac{L_w}{M} = 0.00525 \text{ m}$.

### Numerical Scheme and Boundary Conditions
An explicit scheme is used for internal nodes, while boundary nodes are solved implicitly using control volumes of width $\Delta x / 2$:

1.  **Outer Boundary Node ($T_0$):**
    Exposed to external convection with ambient air ($T_{air}$) and heat transfer coefficient ($U_{dry}$ or $U_{roof}$):
    $$T_0^{n+1} = \frac{\text{coeff0} \cdot T_0^n + U_{dry} T_{air} + \frac{k_w}{\Delta x} T_1^n}{\text{coeff0} + U_{dry} + \frac{k_w}{\Delta x}}$$
    where $\text{coeff0} = \frac{\rho_w C_{p,w} \Delta x}{2 \Delta t}$.

2.  **Internal Nodes ($T_1, T_2, T_3$):**
    $$T_i^{n+1} = T_i^n + \frac{\Delta t \cdot \alpha_w}{\Delta x^2} \left( T_{i-1}^n - 2 T_i^n + T_{i+1}^n \right)$$

3.  **Inner Boundary Node ($T_4$):**
    Exposed to internal convection with the vapor ($T_{vap}$ or $T_{v,roof}$) with an internal heat transfer coefficient $h_{int} = 5.0 \text{ W/(m}^2\text{K)}$:
    $$T_4^{n+1} = \frac{\text{coeff4} \cdot T_4^n + \frac{k_w}{\Delta x} T_3^n + h_{int} T_{vap}}{\text{coeff4} + \frac{k_w}{\Delta x} + h_{int}}$$
    where $\text{coeff4} = \frac{\rho_w C_{p,w} \Delta x}{2 \Delta t}$.

### Heat Rates and Partitioning ($\eta_{evap}$)
The heat rates are calculated from the inner wall temperatures ($T_4$):
*   **Dry Wall Heat Rate:** $Q_{dry} = h_{int,dry} A_{dry} (T_{dry,wall}[4] - T_{vap})$
*   **Roof Heat Rate:** $Q_{roof} = h_{int,roof} A_T (T_{roof,wall}[4] - T_{v,roof})$

A portion of the dry wall heat ingress is redirected directly to the liquid interface as latent heat of vaporization (representing wall boiling), governed by the bypass efficiency coefficient $\eta_{evap}$:
*   **Vapor Heat Ingress:** $Q_V = Q_{dry} (1.0 - \eta_{evap}) + Q_{roof}$
*   **Wall Boiling Heat (to Liquid):** $Q_{L,wb} = \eta_{evap} Q_{dry}$

---

## 3. Average Wall Temperature Calculation

To provide a comparable metric for the wall temperature between the single-phase and multiphase models, the single-phase solver computes a volume-averaged wall temperature $T_{wall,avg}$:
$$T_{wall,avg} = \frac{T_{bottom,avg} A_{bot,wedge} + T_{wet,avg} A_{wet,wedge} + T_{dry,avg} A_{dry,wedge} + T_{roof,avg} A_{roof,wedge}}{A_{wall,total}}$$
where:
*   $T_{bottom,avg}$ and $T_{wet,avg}$ are computed directly from the mesh boundary fields (`bottom` and `tank_wall` patches).
*   $T_{dry,avg}$ and $T_{roof,avg}$ are calculated as the mean temperatures of the 5-node 1-D wall models.
*   $A_{dry,wedge}$ and $A_{roof,wedge}$ are scaled to match the wedge geometry using the wedge-to-360 scaling factor.

The result is saved at each timestep to [postProcessing/T_wall_average/0/volFieldValue.dat](file:///home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/singlephase/Kang/neq_new_etawall/LF_95/postProcessing/T_wall_average/0/volFieldValue.dat).

---

## 4. Heat Partitioning Coefficient ($\eta$) Analysis

The bypass efficiency or heat partitioning coefficient ($\eta$) represents the fraction of heat entering the dry wall that bypasses the vapor phase and directly drives liquid boiling/evaporation.

*   **Multiphase Model ($\eta_w$):**
    Calculated dynamically using a coded function object:
    $$\eta_w = 1.0 - \frac{Q_{int}}{Q_{ext}}$$
    where $Q_{ext}$ is the external heat flux entering the solid wall above the liquid level threshold, and $Q_{int}$ is the heat flux passing from the solid wall into the cryogen phase. Due to the high thermal resistance of the vapor and gas superheating, $\eta_w$ starts at $\approx 1.0$ and asymptotically drops to $\approx 0.9847$ as thermal boundary layers develop (around $t = 80 \text{ s}$).
*   **Single-Phase Model ($\eta_{evap}$):**
    Configured as a constant value $\eta_{evap} = 0.9847$ in [constant/transportProperties](file:///home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/singlephase/Kang/neq_new_etawall/LF_95/constant/transportProperties#L73). This value is calibrated to match the long-term asymptotic behavior observed in the multiphase simulation.

### Figure: $\eta$ Comparison
![Comparison of Heat Partitioning Coefficient (eta) between Multiphase (Dynamic) and Single-Phase (Constant) Models](/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2/eta_comparison.png)

---

## 5. Bulk Comparison Metrics (LF = 95%)

The overall comparison between the multiphase model and the single-phase model (calibrated with $\eta_{evap} = 0.9847$) is shown below:

### Figure: Bulk Model Comparison
![Bulk Comparison of Pressure Rise, Liquid/Vapor Temperatures, Vapour Volume, and Average Wall Temperature](/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2/comparison_LF95.png)

### Comparison Summary
*   **Pressure Rise:** The single-phase Boussinesq model closely matches the Eulerian multiphase model, confirming that the transient 1D wall model and calibrated $\eta_{evap}$ capture the pressurization kinetics.
*   **Vapor Superheating:** The single-phase model matches the volume-averaged vapor temperature progression, verifying the vapor-side heat transfer scaling.
*   **Wall Temperature:** The 1-D transient conduction model effectively tracks the average temperature of the dry wall solid.
