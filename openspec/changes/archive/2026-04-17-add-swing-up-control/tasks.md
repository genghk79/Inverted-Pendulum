## 1. controllers.py — New EnergySwingUp class

- [x] 1.1 Add `import numpy as np` to controllers.py (currently missing)
- [x] 1.2 Add `EnergySwingUp.__init__(self, pend_len, pend_mass, k_energy, v_max)` storing physical params and gains
- [x] 1.3 Add `EnergySwingUp.forward(self, theta, theta_d) -> float` computing `E = 0.5*m*l²*θ̇² - m*g*l*(cos θ + 1)` and returning `clip(k*E*sign(θ̇*cos θ), -v_max, +v_max)`

## 2. controllers.py — PIDctrl.reset()

- [x] 2.1 Add `PIDctrl.reset(self, t_current: float) -> None` that resets `sig_in`, `sig_out` to `[0, 0, 0]` and `t` to `[t_current]`

## 3. main.py — CLI arguments

- [x] 3.1 Add `--k_swingup` argument (float, default 10.0)
- [x] 3.2 Add `--v_max_swingup` argument (float, default 5.0)
- [x] 3.3 Add `--theta_thresh` argument (float, default 0.2)
- [x] 3.4 Add `--theta_d_thresh` argument (float, default 1.5)

## 4. main.py — Mode logic and simulation loop

- [x] 4.1 Import and instantiate `EnergySwingUp` alongside `PIDctrl`
- [x] 4.2 Add `_near_upright(theta, theta_d, theta_thresh, theta_d_thresh) -> bool` helper
- [x] 4.3 Set initial `mode` ('swing_up' or 'stabilise') from initial conditions using `_near_upright`
- [x] 4.4 Restructure simulation loop: extract `theta` and `theta_d` each step, check transition condition, branch on mode to compute `sig`, remove separate `ctrl_err` list

## 5. Verification

- [x] 5.1 Run default parameters (`theta_init=3.0`) — confirm stabilise-only path unchanged
- [x] 5.2 Run `--theta_init 0.0 --t_max 15` — confirm swing-up then stabilise in animation
- [x] 5.3 Run `--theta_init 1.5 --t_max 15` — confirm swing-up from 90°
