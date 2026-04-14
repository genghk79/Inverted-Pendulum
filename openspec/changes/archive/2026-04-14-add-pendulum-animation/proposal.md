## Why

The simulation currently only produces static plots of angle, position, and control signal over time. A real-time animation of the cart-pendulum system would make it much easier to visually debug controller behavior and build intuition about the physical dynamics.

## What Changes

- Add a real-time animation that plays after the simulation completes, showing the cart-pendulum system side-by-side with live-updating plots
- Add an `--anim_speed` CLI argument to control animation playback speed (default 1.0x real-time)
- Replace the existing static plots with the animation's integrated plot panels (pendulum angle, cart position, control signal)

## Capabilities

### New Capabilities
- `pendulum-animation`: Real-time animated visualization of the cart-pendulum system with synchronized time-series plots

### Modified Capabilities

## Impact

- `src/main.py`: Modified to add animation after the simulation loop, replacing the current static plot display
- No new dependencies required (uses `matplotlib.animation` which is part of the existing matplotlib dependency)
