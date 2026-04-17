## ADDED Requirements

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
