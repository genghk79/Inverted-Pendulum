## Why

The simulation currently only supports PID stabilisation, which is only valid near the upright equilibrium. Starting the pendulum from rest (hanging down) or any large-angle initial condition produces no useful behaviour. Adding energy-based swing-up control enables the simulation to work from any initial condition.

## What Changes

- New `EnergySwingUp` controller class that pumps mechanical energy into the pendulum using a sign-based voltage control law
- New `PIDctrl.reset()` method to cleanly initialise the PID at the moment of hand-off
- Auto mode selection at startup: code determines swing-up vs stabilise based on initial conditions vs configurable thresholds
- Hard switch from swing-up to PID once the pendulum enters the capture region (|π − θ| < θ_thresh and |θ̇| < θ̇_thresh)
- Four new CLI arguments for energy controller tuning and transition thresholds

## Capabilities

### New Capabilities

- `swing-up-control`: Energy-based swing-up controller that drives the pendulum from any initial angle to the upright capture region, where PID takes over

### Modified Capabilities

- `pendulum-animation`: No requirement changes — animation already handles arbitrary θ trajectories. No spec delta needed.

## Impact

- `src/controllers.py`: new `EnergySwingUp` class; `reset()` method added to `PIDctrl`
- `src/main.py`: four new CLI args, mode-selection logic, restructured simulation loop
- No changes to `models.py` or `animation.py`
- No breaking changes — existing default parameters (`theta_init=3.0`) continue to start in stabilise mode
