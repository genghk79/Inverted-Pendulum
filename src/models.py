"""Models for inverted pendulum simulation.

This module contains classes for modeling the cart-pendulum system dynamics,
including the cart motor dynamics and pendulum physics simulation using
Runge-Kutta 4th order integration.
"""

import numpy as np


class Cart:
    """First-order model for cart motor/wheel dynamics.

    Models the cart velocity response to control voltage using a discrete
    first-order transfer function derived via bilinear transform.

    Attributes:
        gain: System gain relating input voltage to steady-state velocity.
        t_const: Time constant of the first-order system.
        dt: Simulation time step in seconds.
        pos: List of cart positions over time.
        vel: List of cart velocities over time.
        acc: List of cart accelerations over time.
        t: List of time values.
    """

    def __init__(
        self,
        gain: float,
        t_const: float,
        dt: float,
        pos_init: float = 0,
        vel_init: float = 0,
        acc_init: float = 0,
    ) -> None:
        """Initialize the Cart model.

        Args:
            gain: System gain (velocity per unit input at steady state).
            t_const: Time constant of the first-order dynamics in seconds.
            dt: Simulation time step in seconds.
            pos_init: Initial cart position in meters.
            vel_init: Initial cart velocity in m/s.
            acc_init: Initial cart acceleration in m/s^2.
        """
        self.gain = gain
        self.t_const = t_const
        self.dt = dt
        self.vel_prev = vel_init
        self.pos_prev = pos_init
        self.v_prev = 0
        self.a = self.gain / (1 + 2 * self.t_const / self.dt)
        self.b = (1 - 2 * self.t_const / self.dt) / (1 + 2 * self.t_const / self.dt)

        self.pos: list[float] = [pos_init]
        self.vel: list[float] = [vel_init]
        self.acc: list[float] = [acc_init]
        self.t: list[float] = [0]

    def forward(self, v_ctrl: float) -> None:
        """Advance the cart simulation by one time step.

        Computes the new velocity using the discrete transfer function,
        then derives acceleration and position.

        Args:
            v_ctrl: Control voltage input to the cart motor.
        """
        vel = self.a * (v_ctrl + self.v_prev) - self.b * self.vel[-1]
        acc = (vel - self.vel[-1]) / self.dt
        pos = self.pos[-1] + (vel + self.vel[-1]) / 2 * self.dt
        self.v_prev = v_ctrl
        self.vel.append(vel)
        self.pos.append(pos)
        self.acc.append(acc)
        self.t.append(self.t[-1] + self.dt)


class RK4_model:
    """Pendulum dynamics model using Runge-Kutta 4th order integration.

    Simulates a simple pendulum attached to a moving cart, including
    viscous and Coulomb friction effects.

    Attributes:
        pend_len: Length of the pendulum in meters.
        pend_mass: Mass of the pendulum in kg.
        fric_visc: Viscous friction coefficient.
        fric_coul: Coulomb friction coefficient.
        g: Gravitational acceleration (9.81 m/s^2).
        dt: Simulation time step in seconds.
        theta: List of pendulum angles over time in radians.
        theta_d: List of pendulum angular velocities over time in rad/s.
        t: List of time values.
    """

    def __init__(
        self,
        pend_len: float,
        pend_mass: float,
        fric_visc: float,
        fric_coul: float,
        dt: float,
        theta_init: float = 0,
        theta_d_init: float = 0,
    ) -> None:
        """Initialize the pendulum model.

        Args:
            pend_len: Length of the pendulum in meters.
            pend_mass: Mass of the pendulum in kg.
            fric_visc: Viscous friction coefficient (torque per angular velocity).
            fric_coul: Coulomb friction coefficient (constant friction torque).
            dt: Simulation time step in seconds.
            theta_init: Initial pendulum angle in radians (0 = hanging down).
            theta_d_init: Initial angular velocity in rad/s.
        """
        self.pend_len = pend_len
        self.pend_mass = pend_mass
        self.fric_visc = fric_visc
        self.fric_coul = fric_coul
        self.g = 9.81
        self.dt = dt

        self.theta: list[float] = [theta_init]
        self.theta_d: list[float] = [theta_d_init]
        self.t: list[float] = [0]

    def func(self, cart_acc: float, theta: float, theta_d: float) -> np.ndarray:
        """Compute the state derivatives for the pendulum dynamics.

        Implements the equation of motion for a pendulum on a moving cart,
        including friction effects.

        Args:
            cart_acc: Cart acceleration in m/s^2.
            theta: Current pendulum angle in radians.
            theta_d: Current angular velocity in rad/s.

        Returns:
            Array containing [theta_dot, theta_double_dot].
        """
        theta_dd = (
            -cart_acc * np.cos(theta)
            - self.g * np.sin(theta)
            - (self.fric_visc * theta_d + self.fric_coul * np.sign(theta_d))
            / self.pend_mass
        ) / self.pend_len
        return np.array([theta_d, theta_dd])

    def forward(self, cart_acc: float) -> None:
        """Advance the pendulum simulation by one time step using RK4.

        Uses the 4th order Runge-Kutta method to integrate the pendulum
        equations of motion.

        Args:
            cart_acc: Cart acceleration in m/s^2 for this time step.
        """
        k1 = self.dt * self.func(cart_acc, self.theta[-1], self.theta_d[-1])
        k2 = self.dt * self.func(
            cart_acc, self.theta[-1] + k1[0] / 2, self.theta_d[-1] + k1[1] / 2
        )
        k3 = self.dt * self.func(
            cart_acc, self.theta[-1] + k2[0] / 2, self.theta_d[-1] + k2[1] / 2
        )
        k4 = self.dt * self.func(
            cart_acc, self.theta[-1] + k3[0], self.theta_d[-1] + k3[1]
        )

        theta_1 = self.theta[-1] + (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]) / 6
        theta_d_1 = self.theta_d[-1] + (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]) / 6
        self.t.append(self.t[-1] + self.dt)
        self.theta.append(theta_1)
        self.theta_d.append(theta_d_1)

class Plant:
    """Combined cart-pendulum system model.

    Combines the cart motor dynamics and pendulum physics into a single
    plant model for the inverted pendulum system.

    Attributes:
        cart: Cart model instance.
        pend: Pendulum model instance (RK4_model).
    """

    def __init__(
        self,
        gain: float,
        t_const: float,
        pend_len: float,
        pend_mass: float,
        fric_visc: float,
        fric_coul: float,
        dt: float,
        pos_init: float = 0,
        vel_init: float = 0,
        acc_init: float = 0,
        theta_init: float = 0,
        theta_d_init: float = 0,
    ) -> None:
        """Initialize the plant model.

        Args:
            gain: Cart motor gain.
            t_const: Cart motor time constant in seconds.
            pend_len: Pendulum length in meters.
            pend_mass: Pendulum mass in kg.
            fric_visc: Pendulum viscous friction coefficient.
            fric_coul: Pendulum Coulomb friction coefficient.
            dt: Simulation time step in seconds.
            pos_init: Initial cart position in meters.
            vel_init: Initial cart velocity in m/s.
            acc_init: Initial cart acceleration in m/s^2.
            theta_init: Initial pendulum angle in radians.
            theta_d_init: Initial angular velocity in rad/s.
        """
        self.cart = Cart(
            gain, t_const, dt, pos_init=pos_init, vel_init=vel_init, acc_init=acc_init
        )
        self.pend = RK4_model(
            pend_len,
            pend_mass,
            fric_visc,
            fric_coul,
            dt,
            theta_init=theta_init,
            theta_d_init=theta_d_init,
        )

    def forward(self, v_ctrl: float) -> None:
        """Advance the entire plant simulation by one time step.

        Updates both cart and pendulum states based on the control input.

        Args:
            v_ctrl: Control voltage input to the cart motor.
        """
        self.cart.forward(v_ctrl)
        self.pend.forward(self.cart.acc[-1])