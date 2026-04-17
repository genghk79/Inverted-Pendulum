"""Controllers for inverted pendulum system.

This module contains controller implementations for stabilizing
the inverted pendulum, including a discrete PID controller with
derivative filtering and an energy-based swing-up controller.
"""

import numpy as np


class PIDctrl:
    """Discrete PID controller with derivative low-pass filter.

    Implements a PID controller in discrete form using a difference equation
    derived via bilinear transform. Includes a first-order low-pass filter
    on the derivative term to reduce noise amplification.

    Attributes:
        C: Intermediate coefficient for the difference equation.
        A3: Coefficient for current input.
        A2: Coefficient for input at t-1.
        A1: Coefficient for input at t-2.
        A0: Coefficient for input at t-3.
        dt: Controller sample time in seconds.
        t: List of time values.
        sig_in: List of input signal history.
        sig_out: List of output signal history.
    """

    def __init__(
        self, Kp: float, Ki: float, Kd: float, Tf: float, dt: float
    ) -> None:
        """Initialize the PID controller.

        Args:
            Kp: Proportional gain.
            Ki: Integral gain.
            Kd: Derivative gain.
            Tf: Derivative filter time constant in seconds.
            dt: Controller sample time in seconds.
        """
        self.C = (dt - 2 * Tf) / (dt + 2 * Tf)
        self.A3 = (2 * Kp + Ki * dt + 4 * Kd * (2 * Tf + dt)) / (2 * (2 * Tf + dt) ** 2)
        self.A2 = (2 * Kp * self.C + Ki * dt * (2 + self.C) - 4 * Kd * (2 * Tf + dt)) / (
            2 * (2 * Tf + dt) ** 2
        )
        self.A1 = (-2 * Kp + Ki * dt * (1 + 2 * self.C) - 4 * Kd * (2 * Tf + dt)) / (
            2 * (2 * Tf + dt) ** 2
        )
        self.A0 = (-2 * Kp * self.C + Ki * dt * self.C + 4 * Kd * (2 * Tf + dt)) / (
            2 * (2 * Tf + dt) ** 2
        )
        self.dt = dt

        self.t: list[float] = [0]
        self.sig_in: list[float] = [0, 0, 0]
        self.sig_out: list[float] = [0, 0, 0]

    def forward(self, x: float) -> None:
        """Compute one step of the PID controller.

        Applies the discrete PID difference equation to compute the
        control output from the error input.

        Args:
            x: Error input signal (setpoint - measured value).
        """
        y = (
            self.A3 * x
            + self.A2 * self.sig_in[-1]
            + self.A1 * self.sig_in[-2]
            + self.A0 * self.sig_in[-3]
            - self.C * self.sig_out[-1]
            + self.sig_out[-2]
            + self.C * self.sig_out[-3]
        )
        self.sig_in.append(x)
        self.sig_out.append(y)
        self.t.append(self.t[-1] + self.dt)

    def reset(self, t_current: float) -> None:
        """Reset controller state for a clean hand-off from swing-up.

        Args:
            t_current: Current simulation time in seconds.
        """
        self.t = [t_current]
        self.sig_in = [0, 0, 0]
        self.sig_out = [0, 0, 0]


class EnergySwingUp:
    """Energy-based swing-up controller for the inverted pendulum.

    Pumps mechanical energy into the pendulum by choosing the cart voltage
    sign based on the sign of theta_dot * cos(theta). Drives total pendulum
    energy from -2mgl (hanging) toward 0 (upright).

    The energy is defined with zero at the upright position (theta=pi):
        E = 0.5 * m * l^2 * theta_d^2 - m * g * l * (cos(theta) + 1)

    Control law (voltage output):
        u = clip(k * E * sign(theta_d * cos(theta)), -v_max, +v_max)
    """

    def __init__(
        self,
        pend_len: float,
        pend_mass: float,
        k_energy: float,
        v_max: float,
    ) -> None:
        """Initialize the swing-up controller.

        Args:
            pend_len: Pendulum length in meters.
            pend_mass: Pendulum mass in kg.
            k_energy: Energy controller gain in V/J.
            v_max: Voltage saturation limit in V.
        """
        self.l = pend_len
        self.m = pend_mass
        self.g = 9.81
        self.k = k_energy
        self.v_max = v_max

    def forward(self, theta: float, theta_d: float) -> float:
        """Compute the swing-up control voltage.

        Args:
            theta: Current pendulum angle in radians (0=hanging, pi=upright).
            theta_d: Current angular velocity in rad/s.

        Returns:
            Control voltage to apply to the cart.
        """
        E = 0.5 * self.m * self.l ** 2 * theta_d ** 2 - self.m * self.g * self.l * (np.cos(theta) + 1)
        direction = theta_d * np.cos(theta)
        u = self.k * E * (np.sign(direction) if direction != 0 else 1.0)
        return float(np.clip(u, -self.v_max, self.v_max))