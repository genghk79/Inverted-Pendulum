## Why

When watching the animation it is not obvious whether the pendulum is being driven by the energy-based swing-up controller or the PID stabiliser. Adding a visible mode label makes the control behaviour immediately readable, which is especially useful when the automatic switch happens mid-simulation.

## What Changes

- `animate()` accepts a new `ctrl_mode` parameter — a list of mode strings (`'swing_up'` or `'stabilise'`) parallel to the existing data arrays
- The animation panel displays a text label in the top-left corner showing the active controller, colour-coded (orange for swing-up, green for stabilise) and updated each frame
- `main.py` builds and passes the mode list to `animate()`

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `pendulum-animation`: new requirement — animation panel SHALL display the active controller mode label, updated each frame

## Impact

- `src/animation.py`: new `ctrl_mode` parameter on `animate()`, text artist added and updated in `update()`
- `src/main.py`: mode tracked per simulation step, passed to `animate()`
- No changes to `controllers.py`, `models.py`, or any specs outside `pendulum-animation`
