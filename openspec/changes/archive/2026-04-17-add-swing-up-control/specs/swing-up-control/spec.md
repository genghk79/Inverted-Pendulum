## ADDED Requirements

### Requirement: Energy-based swing-up control law
The system SHALL implement an energy controller that computes a voltage signal to drive the pendulum's total mechanical energy toward zero (the upright equilibrium energy). The energy SHALL be computed as `E = 0.5 * m * l² * θ̇² - m * g * l * (cos θ + 1)`, which equals zero at the upright position (θ=π) and −2mgl at the hanging position (θ=0). The control voltage SHALL be `clip(k * E * sign(θ̇ * cos θ), −v_max, +v_max)`, where `k` is a configurable gain (V/J) and `v_max` is a configurable saturation limit (V).

#### Scenario: Energy pumped from hanging position
- **WHEN** the pendulum starts at θ=0 with θ̇=0 and receives a small perturbation
- **THEN** the controller output drives the cart back and forth, increasing the pendulum's mechanical energy each swing until E approaches zero

#### Scenario: Control saturates at voltage limit
- **WHEN** `k * |E|` exceeds `v_max`
- **THEN** the controller output is clipped to ±v_max

#### Scenario: Output is zero at upright
- **WHEN** θ=π and θ̇=0 (perfect upright equilibrium)
- **THEN** E=0 and the controller output is zero

### Requirement: Automatic mode selection from initial conditions
The system SHALL determine the initial control mode from the initial conditions `(theta_init, theta_d_init)`. If `|π − theta_init| < theta_thresh` AND `|theta_d_init| < theta_d_thresh`, the system SHALL start in stabilise mode (PID). Otherwise it SHALL start in swing-up mode.

#### Scenario: Near-upright start uses stabilise mode
- **WHEN** `theta_init=3.0` and `theta_d_init=0` (default values) with default thresholds `theta_thresh=0.2`, `theta_d_thresh=1.5`
- **THEN** the simulation starts directly in stabilise (PID) mode, preserving existing behaviour

#### Scenario: Hanging start uses swing-up mode
- **WHEN** `theta_init=0.0` and `theta_d_init=0`
- **THEN** the simulation starts in swing-up mode

#### Scenario: Intermediate angle uses swing-up mode
- **WHEN** `theta_init=1.5` (90°) and `theta_d_init=0`
- **THEN** the simulation starts in swing-up mode

### Requirement: Hard switch to PID at capture region
The system SHALL monitor the pendulum state every simulation timestep while in swing-up mode. When `|π − θ| < theta_thresh` AND `|θ̇| < theta_d_thresh`, the system SHALL immediately switch to stabilise (PID) mode. The PID state SHALL be reset to zero history at the moment of the switch, with its time reference set to the current simulation time. The switch SHALL occur at most once per simulation run.

#### Scenario: Switch triggers at capture region entry
- **WHEN** the pendulum angle and angular velocity both enter the capture region during swing-up
- **THEN** subsequent control outputs come from the PID controller, not the energy controller

#### Scenario: PID starts without integrator wind-up
- **WHEN** the switch to PID occurs
- **THEN** the PID's input/output history is zero and its internal time matches the current simulation time

#### Scenario: No switch when already in stabilise mode
- **WHEN** the simulation starts in stabilise mode (initial conditions inside capture region)
- **THEN** no mode switch occurs during the simulation

### Requirement: Configurable swing-up and transition parameters
The system SHALL expose four CLI arguments for tuning the swing-up controller and transition logic:
- `--k_swingup` (float, default 10.0): energy controller gain in V/J
- `--v_max_swingup` (float, default 5.0): voltage saturation limit in V
- `--theta_thresh` (float, default 0.2): capture region angle half-width in radians
- `--theta_d_thresh` (float, default 1.5): capture region angular velocity half-width in rad/s

#### Scenario: Custom gain changes swing-up aggressiveness
- **WHEN** the user passes `--k_swingup 20.0`
- **THEN** the energy controller uses gain 20.0 V/J, producing larger voltage commands for the same energy error

#### Scenario: Custom thresholds change capture region
- **WHEN** the user passes `--theta_thresh 0.3 --theta_d_thresh 2.0`
- **THEN** the switch to PID occurs when |π−θ| < 0.3 rad AND |θ̇| < 2.0 rad/s
