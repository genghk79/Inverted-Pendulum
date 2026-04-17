"""Main entry point for inverted pendulum simulation.

This module provides a command-line interface for running the inverted
pendulum simulation with configurable parameters for the cart, pendulum,
and PID controller.
"""

import argparse

import numpy as np


def main() -> None:
    """Run the inverted pendulum simulation.

    Parses command-line arguments for simulation parameters, initializes
    the plant and PID controller models, runs the simulation loop, and
    displays plots of the pendulum angle and cart position over time.
    """
    parser = argparse.ArgumentParser(description='Inverted Pendulum Simulation')
    
    # Cart parameters
    parser.add_argument('--gain', type=float, default=1.0, 
                        help='Cart gain (default: 1.0)')
    parser.add_argument('--t_const', type=float, default=0.1,
                        help='Time constant (default: 0.1)')
    
    # Pendulum parameters
    parser.add_argument('--pend_len', type=float, default=0.25,
                        help='Pendulum length in meters (default: 0.25)')
    parser.add_argument('--pend_mass', type=float, default=0.1,
                        help='Pendulum mass in kg (default: 0.1)')
    parser.add_argument('--fric_visc', type=float, default=0.001,
                        help='Viscous friction coefficient (default: 0.001)')
    parser.add_argument('--fric_coul', type=float, default=0.0,
                        help='Coulomb friction coefficient (default: 0.0)')
    
    # Simulation parameters
    parser.add_argument('--dt', type=float, default=0.0001,
                        help='Simulation time step in seconds (default: 0.0001)')
    parser.add_argument('--t_max', type=float, default=10.0,
                        help='Simulation duration in seconds (default: 10.0)')
    
    # Initial conditions
    parser.add_argument('--theta_init', type=float, default=3.0,
                        help='Initial angle in radians (default: 3.0)')
    parser.add_argument('--theta_d_init', type=float, default=0.0,
                        help='Initial angular velocity in rad/s (default: 0.0)')
    
    # Animation parameters
    parser.add_argument('--anim_speed', type=float, default=1.0,
                        help='Animation playback speed multiplier (default: 1.0)')

    # Swing-up controller parameters
    parser.add_argument('--k_swingup', type=float, default=10.0,
                        help='Swing-up energy controller gain in V/J (default: 10.0)')
    parser.add_argument('--v_max_swingup', type=float, default=5.0,
                        help='Swing-up voltage saturation limit in V (default: 5.0)')
    parser.add_argument('--theta_thresh', type=float, default=0.2,
                        help='Capture region angle threshold in radians (default: 0.2)')
    parser.add_argument('--theta_d_thresh', type=float, default=1.5,
                        help='Capture region angular velocity threshold in rad/s (default: 1.5)')

    # PID controller parameters
    parser.add_argument('--Kp', type=float, default=0.005,
                        help='Controller proportional gain (default: 0.005)')
    parser.add_argument('--Ki', type=float, default=0.005,
                        help='Controller integral gain (default: 0.005)')
    parser.add_argument('--Kd', type=float, default=0.05,
                        help='Controller derivative gain (default: 0.05)')
    parser.add_argument('--Tf', type=float, default=0.01,
                        help='Controller derivative low-pass filter time constant in sec (default: 0.01)')
    parser.add_argument('--dt_ctrl', type=float, default=0.002,
                        help='Controller loop period in seconds (default: 0.002)')
    
    args = parser.parse_args()

    def _near_upright(theta: float, theta_d: float) -> bool:
        return abs(np.pi - (theta % (2 * np.pi))) < args.theta_thresh and abs(theta_d) < args.theta_d_thresh

    from models import Plant
    plant = Plant(
        gain=args.gain,
        t_const=args.t_const,
        pend_len=args.pend_len,
        pend_mass=args.pend_mass,
        fric_visc=args.fric_visc,
        fric_coul=args.fric_coul,
        dt=args.dt,
        theta_init=args.theta_init,
        theta_d_init=args.theta_d_init
    )

    from controllers import PIDctrl, EnergySwingUp
    pid = PIDctrl(Kp=args.Kp, Ki=args.Ki, Kd=args.Kd,
                  Tf=args.Tf, dt=args.dt_ctrl)
    swing_up = EnergySwingUp(
        pend_len=args.pend_len,
        pend_mass=args.pend_mass,
        k_energy=args.k_swingup,
        v_max=args.v_max_swingup,
    )

    mode = 'stabilise' if _near_upright(args.theta_init, args.theta_d_init) else 'swing_up'

    ctrl_sig = [0.0]
    ctrl_mode = [mode]

    for _ in range(1, int(args.t_max / args.dt)):
        theta = plant.pend.theta[-1]
        theta_d = plant.pend.theta_d[-1]

        if mode == 'swing_up' and _near_upright(theta, theta_d):
            mode = 'stabilise'
            pid.reset(plant.cart.t[-1])

        if mode == 'swing_up':
            sig = swing_up.forward(theta, theta_d)
        else:
            err = (np.pi - (theta % (2 * np.pi))) + plant.cart.vel[-1] * 0.05
            if plant.cart.t[-1] >= (pid.t[-1] + args.dt_ctrl - args.dt):
                pid.forward(err)
            sig = pid.sig_out[-1]

        ctrl_mode.append(mode)
        ctrl_sig.append(sig)
        plant.forward(sig)

    from animation import animate
    animate(
        cart_pos=plant.cart.pos,
        pend_theta=plant.pend.theta,
        ctrl_sig=ctrl_sig,
        ctrl_mode=ctrl_mode,
        time=plant.pend.t,
        pend_len=args.pend_len,
        dt=args.dt,
        anim_speed=args.anim_speed,
    )

if __name__ == '__main__':
    main()