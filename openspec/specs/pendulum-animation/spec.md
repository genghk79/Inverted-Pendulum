## ADDED Requirements

### Requirement: Animation displays cart-pendulum system
The system SHALL display an animated 2D side-view of the cart-pendulum system after the simulation completes. The cart SHALL be rendered as a rectangle and the pendulum as a line with a circle at the tip. The pendulum pivot point SHALL be at the top-center of the cart. The pendulum tip position SHALL be calculated as `(cart_pos + pend_len * sin(theta), pend_len * cos(theta))`.

#### Scenario: Animation renders cart and pendulum
- **WHEN** the simulation completes and the animation window opens
- **THEN** a cart rectangle and pendulum line+circle are visible in the left panel, positioned according to the simulation data at the current frame

### Requirement: Side-by-side layout with synchronized plots
The animation window SHALL use a GridSpec layout with 3 rows and 2 columns. The animation panel SHALL span all 3 rows of column 0. Column 1 SHALL contain three stacked plots: pendulum angle (row 0), cart position (row 1), and control signal (row 2). Each plot SHALL display the full time-series trace from the start. A vertical marker line SHALL indicate the current animation time on all three plots and SHALL move in sync with the animation.

#### Scenario: Plots show full trace with time marker
- **WHEN** the animation is playing at any point in time
- **THEN** all three right-side plots display their complete time-series data with a vertical line at the current simulation time

#### Scenario: Time marker synchronization
- **WHEN** the animation frame advances
- **THEN** the vertical marker line on all three plots moves to the corresponding simulation time

### Requirement: Real-time playback with speed control
The animation SHALL play at real-time speed by default (1 second of simulation time per 1 second of wall-clock time). A CLI argument `--anim_speed` (type: float, default: 1.0) SHALL control the playback speed multiplier. The frame rate SHALL be fixed at 30fps. The subsample step SHALL be calculated as `round(anim_speed * 0.033 / dt)` to achieve the target playback speed.

#### Scenario: Default real-time playback
- **WHEN** the simulation runs with default arguments
- **THEN** the animation plays at approximately real-time speed (10 seconds of simulation takes approximately 10 seconds to animate)

#### Scenario: Doubled playback speed
- **WHEN** the user passes `--anim_speed 2.0`
- **THEN** the animation plays at approximately 2x real-time (10 seconds of simulation takes approximately 5 seconds to animate)

#### Scenario: Slowed playback
- **WHEN** the user passes `--anim_speed 0.5`
- **THEN** the animation plays at approximately 0.5x real-time (10 seconds of simulation takes approximately 20 seconds to animate)

### Requirement: Fixed viewport sized to data range
The animation panel viewport SHALL be computed from the full range of cart positions in the simulation data. The horizontal bounds SHALL include padding of at least the pendulum length beyond the cart position range to ensure the pendulum tip is always visible. The vertical bounds SHALL accommodate the full pendulum sweep. The viewport SHALL remain fixed throughout the animation.

#### Scenario: Pendulum tip always visible
- **WHEN** the animation is playing at any frame
- **THEN** the cart and the full pendulum (including tip circle) are within the visible area of the animation panel

### Requirement: Animation displays active controller mode label
When a `ctrl_mode` list is provided, the animation panel SHALL display a text label in the top-left corner of the animation axes showing the active controller for the current frame. The label SHALL read `"Swing-Up"` when the mode is `'swing_up'` and `"PID"` when the mode is `'stabilise'`. The label SHALL be colour-coded: `darkorange` for swing-up and `forestgreen` for stabilise. The label SHALL update every frame in sync with the animation. When `ctrl_mode` is `None` (not provided), no label SHALL be shown.

#### Scenario: Swing-up mode label shown
- **WHEN** the animation is playing a frame where `ctrl_mode[i]` is `'swing_up'`
- **THEN** the label in the animation panel reads `"Swing-Up"` and is displayed in orange

#### Scenario: Stabilise mode label shown
- **WHEN** the animation is playing a frame where `ctrl_mode[i]` is `'stabilise'`
- **THEN** the label in the animation panel reads `"PID"` and is displayed in green

#### Scenario: Label updates at mode switch frame
- **WHEN** the animation frame advances across the transition from swing-up to stabilise
- **THEN** the label changes colour and text in the same frame as the switch

#### Scenario: No label when ctrl_mode not provided
- **WHEN** `animate()` is called without a `ctrl_mode` argument
- **THEN** no mode label appears in the animation panel
