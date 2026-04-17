## 1. main.py — Track and pass mode list

- [x] 1.1 Add `ctrl_mode` list initialised to `[mode]` before the simulation loop (captures initial mode)
- [x] 1.2 Append current `mode` to `ctrl_mode` each simulation step (after the transition check, before `plant.forward`)
- [x] 1.3 Pass `ctrl_mode=ctrl_mode` to `animate()`

## 2. animation.py — Accept and display mode label

- [x] 2.1 Add `ctrl_mode: list[str] | None = None` parameter to `animate()` signature and docstring
- [x] 2.2 After numpy conversion of other arrays, convert `ctrl_mode` to a numpy array if not None
- [x] 2.3 Create a `mode_label` text artist on `ax_anim` (top-left, axes-relative coords, `visible=False` initially, bold font)
- [x] 2.4 In `update()`, if `ctrl_mode` is not None: set label text, colour, and `visible=True` based on `ctrl_mode[i]`; include `mode_label` in the return tuple

## 3. Verification

- [x] 3.1 Run `python src/main.py --theta_init 0.0 --t_max 15` and confirm the label reads "Swing-Up" at the start and switches to "PID" mid-animation
- [x] 3.2 Run `python src/main.py` (default, stabilise-only) and confirm the label reads "PID" throughout
