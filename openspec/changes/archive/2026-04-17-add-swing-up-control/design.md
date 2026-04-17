## Context

The simulation loop in `main.py` passes a voltage signal to `plant.forward()`, which feeds a first-order cart model (gain=1.0, τ=0.1 s by default). The `PIDctrl` in `controllers.py` uses a discrete bilinear-transform difference equation and accumulates input/output history from time zero. There is currently no mechanism to start from large-angle initial conditions.

The energy-based swing-up approach (Åström & Furuta 2000) controls the total mechanical energy of the pendulum by choosing the sign of the cart acceleration proportional to `θ̇·cos θ`. The control law naturally switches between pumping and removing energy depending on the sign of `(E − E₀)`.

## Goals / Non-Goals

**Goals:**
- Support any initial `(θ, θ̇)` by automatically selecting swing-up or stabilise mode
- Implement the energy control law as a new stateless controller class
- Hard-switch to PID once the pendulum enters the configurable capture region
- Preserve all existing default behaviour (no regression for `theta_init=3.0`)

**Non-Goals:**
- Cart position bounding / feedback linearisation (future work)
- Soft/weighted switching between controllers
- Minimum-time (bang-bang) swing-up strategies
- Any changes to the animation or models

## Decisions

### D1: Energy formula convention
**Decision**: Express energy with our code's angle convention (θ=0 hanging, θ=π upright):

```
E = ½·m·l²·θ̇² - m·g·l·(cos θ + 1)
```

E = 0 at upright, E = −2mgl at hanging.

**Rationale**: The wiki source uses θ=0 at upright; translating to the existing code convention avoids angle-mapping throughout the controller and models.

---

### D2: Controller output unit — voltage, not acceleration
**Decision**: `EnergySwingUp.forward()` returns a voltage value (same units as PID output), not a cart acceleration.

**Rationale**: `plant.forward()` takes voltage. Computing the voltage required for a target acceleration would require inverting the cart's discrete transfer function and accessing internal cart state (`v_prev`). Instead, the gain `k_energy` (V/J) absorbs the unit conversion and can be tuned. The cart dynamics naturally limit the resulting acceleration.

**Alternative considered**: Invert the cart model to command acceleration exactly. Rejected — tight coupling to `Cart` internals, added complexity, no meaningful benefit for this use case.

---

### D3: Hard switch, PID reset at handoff
**Decision**: At the first timestep where the capture condition is met, reset the PID's input/output history and time reference, then switch to PID permanently.

**Rationale**: The PID integrator has accumulated no meaningful history during swing-up (it was idle). A hard reset avoids a large initial transient. Soft blending requires maintaining both controllers simultaneously and adds tuning parameters; the benefit is marginal for a first implementation.

---

### D4: Mode auto-detection from initial conditions
**Decision**: Evaluate the same capture condition on `(theta_init, theta_d_init)` to set the initial mode. No explicit `--mode` CLI flag.

**Rationale**: The capture condition is the natural definition of "close enough to upright for PID to work." Re-using it for initialisation avoids a redundant parameter and ensures consistency — if the thresholds change, initialisation changes automatically.

## Risks / Trade-offs

- **Gain sensitivity**: `k_swingup` and `v_max_swingup` require tuning per physical setup. Wrong defaults could prevent swing-up or cause excessive oscillation. Mitigation: defaults chosen to work with the standard parameter set; user can tune via CLI.
- **Hard switch transient**: Even with PID reset, there may be a brief control bump at the moment of transition due to cart velocity. Mitigation: the transition thresholds are conservative enough (|θ-π| < 0.2 rad, |θ̇| < 1.5 rad/s) that the PID should handle the residual error. Soft switching is a documented future improvement.
- **No cart bounding**: For long simulations or small `n = u_max/g`, the cart can drift significantly during swing-up. Mitigation: flagged as future work; users can observe and increase `t_max` if needed.
