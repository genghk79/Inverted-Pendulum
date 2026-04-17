"""Animation for inverted pendulum simulation.

Provides a real-time animated visualization of the cart-pendulum system
with synchronized time-series plots.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation
from matplotlib.gridspec import GridSpec


def animate(
    cart_pos: list[float],
    pend_theta: list[float],
    ctrl_sig: list[float],
    time: list[float],
    pend_len: float,
    dt: float,
    anim_speed: float = 1.0,
    ctrl_mode: list[str] | None = None,
) -> None:
    """Display a real-time animation of the cart-pendulum system.

    Shows a side-by-side view: animated cart+pendulum on the left,
    and three synchronized time-series plots on the right (pendulum
    angle, cart position, control signal).

    Args:
        cart_pos: Cart position over time in meters.
        pend_theta: Pendulum angle over time in radians.
        ctrl_sig: Control signal over time.
        time: Time values in seconds.
        pend_len: Pendulum length in meters.
        dt: Simulation time step in seconds.
        anim_speed: Playback speed multiplier (default 1.0 = real-time).
        ctrl_mode: Controller mode per timestep ('swing_up' or 'stabilise').
            When provided, a colour-coded label is shown on the animation panel.
    """
    fps = 30
    interval_ms = 1000 / fps
    step = max(1, round(anim_speed * (interval_ms / 1000) / dt))
    frame_indices = list(range(0, len(time), step))

    cart_pos = np.asarray(cart_pos)
    pend_theta = np.asarray(pend_theta)
    ctrl_sig = np.asarray(ctrl_sig)
    time = np.asarray(time)
    ctrl_mode = np.asarray(ctrl_mode) if ctrl_mode is not None else None

    # Viewport bounds for animation panel
    cart_min, cart_max = cart_pos.min(), cart_pos.max()
    cart_w = 0.08 * pend_len / 0.25  # cart width scales with pendulum
    cart_h = 0.04 * pend_len / 0.25
    x_pad = pend_len + cart_w
    x_min = cart_min - x_pad
    x_max = cart_max + x_pad
    # Ensure minimum width so it doesn't look squished
    if x_max - x_min < 4 * pend_len:
        mid = (x_min + x_max) / 2
        x_min = mid - 2 * pend_len
        x_max = mid + 2 * pend_len
    y_min = -pend_len * 0.3
    y_max = pend_len * 1.5

    # --- Figure and layout ---
    fig = plt.figure(figsize=(14, 7))
    gs = GridSpec(3, 2, figure=fig, width_ratios=[1.2, 1], hspace=0.4, wspace=0.3)

    ax_anim = fig.add_subplot(gs[:, 0])
    ax_angle = fig.add_subplot(gs[0, 1])
    ax_pos = fig.add_subplot(gs[1, 1])
    ax_ctrl = fig.add_subplot(gs[2, 1])

    # --- Animation panel setup ---
    ax_anim.set_xlim(x_min, x_max)
    ax_anim.set_ylim(y_min, y_max)
    ax_anim.set_aspect('equal')
    ax_anim.set_xlabel('position (m)')
    ax_anim.set_ylabel('height (m)')
    ax_anim.set_title('Cart-Pendulum System')

    # Rail line
    ax_anim.axhline(y=0, color='gray', linewidth=1, linestyle='--')

    # Controller mode label (top-left, axes-relative)
    mode_label = ax_anim.text(
        0.02, 0.95, '', transform=ax_anim.transAxes,
        fontsize=11, fontweight='bold', va='top', visible=False,
    )

    # Cart rectangle (positioned by bottom-left corner)
    cart_patch = patches.FancyBboxPatch(
        (0 - cart_w / 2, -cart_h / 2), cart_w, cart_h,
        boxstyle="round,pad=0.005",
        facecolor='steelblue', edgecolor='black', linewidth=1.5,
    )
    ax_anim.add_patch(cart_patch)

    # Pendulum rod and bob
    pend_line, = ax_anim.plot([], [], 'k-', linewidth=2)
    bob_radius = pend_len * 0.12
    bob = plt.Circle((0, 0), bob_radius, fc='firebrick', ec='black', linewidth=1.5, zorder=5)
    ax_anim.add_patch(bob)

    # --- Plot panels setup (full traces drawn upfront) ---
    ax_angle.plot(time, pend_theta, color='tab:blue', linewidth=0.8)
    ax_angle.set_ylabel('angle (rad)')
    ax_angle.set_title('Pendulum Angle')
    ax_angle.grid(True, alpha=0.3)
    vline_angle = ax_angle.axvline(x=0, color='red', linewidth=1)

    ax_pos.plot(time, cart_pos, color='tab:orange', linewidth=0.8)
    ax_pos.set_ylabel('position (m)')
    ax_pos.set_title('Cart Position')
    ax_pos.grid(True, alpha=0.3)
    vline_pos = ax_pos.axvline(x=0, color='red', linewidth=1)

    ax_ctrl.plot(time, ctrl_sig, color='tab:green', linewidth=0.8)
    ax_ctrl.set_xlabel('time (s)')
    ax_ctrl.set_ylabel('signal')
    ax_ctrl.set_title('Control Signal')
    ax_ctrl.grid(True, alpha=0.3)
    vline_ctrl = ax_ctrl.axvline(x=0, color='red', linewidth=1)

    def update(frame_idx):
        i = frame_indices[frame_idx]
        cx = cart_pos[i]
        theta = pend_theta[i]
        t = time[i]

        # Update cart position
        cart_patch.set_x(cx - cart_w / 2)

        # Update pendulum
        tip_x = cx + pend_len * np.sin(theta)
        tip_y = -pend_len * np.cos(theta)
        pend_line.set_data([cx, tip_x], [0, tip_y])
        bob.set_center((tip_x, tip_y))

        # Update time markers
        vline_angle.set_xdata([t, t])
        vline_pos.set_xdata([t, t])
        vline_ctrl.set_xdata([t, t])

        # Update mode label
        if ctrl_mode is not None:
            if ctrl_mode[i] == 'swing_up':
                mode_label.set_text('Swing-Up')
                mode_label.set_color('darkorange')
            else:
                mode_label.set_text('PID')
                mode_label.set_color('forestgreen')
            mode_label.set_visible(True)

        return cart_patch, pend_line, bob, vline_angle, vline_pos, vline_ctrl, mode_label

    anim = FuncAnimation(
        fig, update, frames=len(frame_indices),
        interval=interval_ms, blit=True, repeat=False,
    )

    fig.subplots_adjust(left=0.06, right=0.96, top=0.94, bottom=0.08)
    plt.show()
