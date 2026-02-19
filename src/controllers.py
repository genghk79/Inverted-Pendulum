"""Controllers for inverted pendulum system.

This module contains controller implementations for stabilizing
the inverted pendulum, including a discrete PID controller with
derivative filtering.
"""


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