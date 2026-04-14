# Inverted Pendulum Simulation

A Python simulation of an inverted pendulum on a cart, controlled by a PID controller. The project models the physical dynamics of the system and demonstrates closed-loop control to balance the pendulum in the upright position.

## Overview

This project simulates a classic control systems problem: balancing an inverted pendulum mounted on a cart. The simulation includes:

- **Cart dynamics**: First-order motor model relating control voltage to cart velocity
- **Pendulum dynamics**: Nonlinear pendulum physics with viscous and Coulomb friction
- **PID controller**: Discrete controller with derivative filtering for stabilization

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

### PID Controller

A discrete PID controller with derivative filtering:

$$C(s) = K_p + \frac{K_i}{s} + \frac{K_d s}{T_f s + 1}$$

The derivative filter time constant $T_f$ reduces noise amplification. The controller is discretized via Tustin transform.

## Project Structure

```
inverted-pendulum/
├── src/
│   ├── models.py       # Cart and pendulum dynamics models
│   ├── controllers.py  # PID controller implementation
│   ├── animation.py    # Real-time animated visualization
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

Example with custom parameters:

```bash
python src/main.py --theta_init 2.8 --Kp 0.01 --t_max 15
```

## Roadmap for Future Work

- [x] Animation of the inverted pendulum
- [ ] Swing-up control scheme
- [ ] Linear Quadratic Regulator (LQR)
- [ ] Model Predictive Control (MPC)
- [ ] Sliding mode control
- [ ] Neural network controller with reinforcement learning
