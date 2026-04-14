## 1. Animation Module

- [x] 1.1 Create `src/animation.py` with a function that accepts simulation data (cart positions, pendulum angles, control signal, time arrays, pendulum length, dt) and animation speed, sets up the GridSpec figure layout (3x2, animation spanning col 0, three plots in col 1), and runs FuncAnimation
- [x] 1.2 Implement the animation panel: draw cart rectangle and pendulum line+circle, compute viewport bounds from cart position range with pendulum-length padding, update positions each frame using subsampled indices
- [x] 1.3 Implement the three right-side plots: draw full traces of pendulum angle, cart position, and control signal upfront; add a vertical marker line to each plot that updates to the current simulation time each frame

## 2. Integration

- [x] 2.1 Add `--anim_speed` CLI argument to `src/main.py` (type: float, default: 1.0)
- [x] 2.2 Replace the existing static plot code in `main.py` with a call to the animation function, passing all required simulation data and the speed parameter
