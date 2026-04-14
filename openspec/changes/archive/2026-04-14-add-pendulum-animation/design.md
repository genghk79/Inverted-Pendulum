## Context

The simulation in `src/main.py` runs a full time-domain simulation of the cart-pendulum system, storing all state history in lists (cart position/velocity/acceleration, pendulum angle/angular velocity, control signal). After the simulation loop completes, static matplotlib plots are displayed. All simulation data is available before any visualization begins.

## Goals / Non-Goals

**Goals:**
- Provide a real-time animated visualization of the cart-pendulum system after simulation completes
- Synchronize the animation with time-series plots of angle, cart position, and control signal
- Allow playback speed control via CLI argument

**Non-Goals:**
- File output (GIF, MP4) — live window only for now
- Trailing/ghosting effects or color-coded pendulum state
- Interactive controls (pause, scrub, restart)
- Real-time animation during simulation — animation runs on pre-computed data

## Decisions

### Animation module placement
**Decision**: Create a new `src/animation.py` module rather than adding animation code to `main.py`.
**Rationale**: The animation logic (figure setup, draw functions, frame update) is self-contained and substantial enough to warrant its own module. `main.py` stays focused on simulation orchestration and simply calls into the animation module.

### Layout approach
**Decision**: Use `matplotlib.gridspec.GridSpec` with a 3x2 grid — animation spans column 0 (all 3 rows), three plot panels stacked in column 1.
**Rationale**: GridSpec gives precise control over subplot sizing and spanning. A 3x2 grid naturally maps to the three right-side plots while allowing the animation to span the full height.

### Frame timing
**Decision**: Fix frame rate at 30fps (interval=33ms) and vary the subsample step to control playback speed.
**Rationale**: Keeping frame rate constant ensures smooth animation regardless of speed setting. Subsampling every `round(speed * 0.033 / dt)` steps maps simulation time to wall-clock time correctly.

### Viewport strategy
**Decision**: Fixed viewport with bounds computed from the full data range of cart position, plus padding proportional to pendulum length.
**Rationale**: Since all data is pre-computed, we can determine exact bounds. The pendulum tip extends beyond cart position by `pend_len`, so padding must account for that. Fixed viewport avoids disorienting camera movement.

### Plot style
**Decision**: Full time-series traces drawn upfront with a vertical marker line indicating current animation time.
**Rationale**: Shows the complete trajectory context, making it easy to anticipate and correlate behavior. The sweeping marker line provides clear temporal synchronization between animation and plots.

## Risks / Trade-offs

- **[Large data arrays]** The simulation produces ~100k points. Subsampling to ~300 frames keeps animation performant, but the vertical marker must index into the full-resolution plot data. → Use `np.searchsorted` or direct index calculation to position the marker efficiently.
- **[Viewport scaling]** If the cart moves very far relative to pendulum length, the pendulum becomes visually tiny. → Acceptable for debugging; the plots provide precise numerical values regardless of visual scale.
