# Inverted Pendulum Simulation

A Python simulation of an inverted pendulum on a cart. The simulation supports the full control problem: energy-based swing-up from any initial angle, automatic transition to PID stabilisation near the upright position, and real-time animation with a controller mode indicator.

## Overview

This project simulates a classic control systems problem: balancing an inverted pendulum mounted on a cart. The simulation includes:

- **Cart dynamics**: First-order motor model relating control voltage to cart velocity
- **Pendulum dynamics**: Nonlinear pendulum physics with viscous and Coulomb friction
- **Swing-up controller**: Energy-based controller that drives the pendulum from any initial angle to the upright capture region
- **PID controller**: Discrete controller with derivative filtering for stabilisation near the upright position
- **Automatic mode switching**: Simulation detects the initial condition and selects swing-up or stabilise mode automatically, switching once the pendulum enters the capture region

## Physics Model

### Cart Model

The cart velocity response to control voltage is modeled as a first-order system:

$$v(s) = V(s) \frac{K}{\tau s + 1}$$

where $K$ is the motor gain and $\tau$ is the time constant. This is discretized using the Tustin (bilinear) transform.

### Pendulum Model

The pendulum dynamics are derived using the Lagrangian approach, resulting in:

$$\ddot{\theta} = -\frac{\ddot{x}_c}{l}\cos(\theta) - \frac{g}{l}\sin(\theta) - \frac{\beta}{ml}\dot{\theta} - \frac{\mu}{ml}\text{sign}(\dot{\theta})$$

where:
- $\theta$ is the pendulum angle (0 = hanging down, $\pi$ = upright)
- $l$ is the pendulum length
- $m$ is the pendulum mass
- $\beta$ is the viscous friction coefficient
- $\mu$ is the Coulomb friction coefficient

The equation is integrated using the 4th-order Runge-Kutta method.

### Swing-Up Controller

An energy-based controller (Åström & Furuta 2000) that pumps mechanical energy into the pendulum by driving the cart in the direction that increases the pendulum's total energy:

$$E = \frac{1}{2}ml^2\dot{\theta}^2 - mgl(\cos\theta + 1)$$

$$u = \text{sat}\bigl(k \cdot E \cdot \text{sign}(\dot{\theta}\cos\theta),\ \pm V_{\max}\bigr)$$

where $E = 0$ at the upright equilibrium. The controller drives $E \to 0$ from any starting angle, then hands off to the PID when both $|\pi - \theta|$ and $|\dot{\theta}|$ fall within configurable thresholds.

### PID Controller

A discrete PID controller with derivative filtering:

$$C(s) = K_p + \frac{K_i}{s} + \frac{K_d s}{T_f s + 1}$$

The derivative filter time constant $T_f$ reduces noise amplification. The controller is discretized via Tustin transform.

## Project Structure

```
inverted-pendulum/
├── src/
│   ├── models.py       # Cart and pendulum dynamics models
│   ├── controllers.py  # Swing-up and PID controller implementations
│   ├── animation.py    # Real-time animated visualization with mode indicator
│   └── main.py         # CLI entry point for running simulations
└── README.md
```

## Installation

Requires Python 3.10+ with numpy and matplotlib.

```bash
uv venv
uv pip install numpy matplotlib
```

## Usage

Run the simulation with default parameters:

```bash
python src/main.py
```

### Command-Line Arguments

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--gain` | 1.0 | Cart motor gain |
| `--t_const` | 0.1 | Cart time constant (s) |
| `--pend_len` | 0.25 | Pendulum length (m) |
| `--pend_mass` | 0.1 | Pendulum mass (kg) |
| `--fric_visc` | 0.001 | Viscous friction coefficient |
| `--fric_coul` | 0.0 | Coulomb friction coefficient |
| `--dt` | 0.0001 | Simulation time step (s) |
| `--t_max` | 10.0 | Simulation duration (s) |
| `--theta_init` | 3.0 | Initial angle (rad) |
| `--theta_d_init` | 0.0 | Initial angular velocity (rad/s) |
| `--Kp` | 0.005 | Proportional gain |
| `--Ki` | 0.005 | Integral gain |
| `--Kd` | 0.05 | Derivative gain |
| `--Tf` | 0.01 | Derivative filter time constant (s) |
| `--dt_ctrl` | 0.002 | Controller loop period (s) |
| `--anim_speed` | 1.0 | Animation playback speed multiplier |
| `--k_swingup` | 10.0 | Swing-up energy controller gain (V/J) |
| `--v_max_swingup` | 5.0 | Swing-up voltage saturation limit (V) |
| `--theta_thresh` | 0.2 | Capture region angle threshold (rad) |
| `--theta_d_thresh` | 1.5 | Capture region angular velocity threshold (rad/s) |

The simulation automatically selects the initial control mode based on the initial conditions and the capture region thresholds. If the pendulum starts within the capture region it uses PID directly; otherwise it uses swing-up until the capture region is reached.

Example — full swing-up from rest:

```bash
python src/main.py --theta_init 0.0 --t_max 15
```

Example — stabilise only (starts near upright):

```bash
python src/main.py --theta_init 2.8 --Kp 0.01 --t_max 15
```

## Roadmap for Future Work

- [x] Animation of the inverted pendulum
- [x] Swing-up control scheme
- [ ] Linear Quadratic Regulator (LQR)
- [ ] Model Predictive Control (MPC)
- [ ] Sliding mode control
- [ ] Neural network controller with reinforcement learning
