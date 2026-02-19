"""Main entry point for inverted pendulum simulation.

This module provides a command-line interface for running the inverted
pendulum simulation with configurable parameters for the cart, pendulum,
and PID controller.
"""

import argparse

import matplotlib.pyplot as plt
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
    
    # Use the arguments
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
    
    from controllers import PIDctrl
    pid = PIDctrl(Kp=args.Kp, Ki=args.Ki, Kd=args.Kd, 
                  Tf=args.Tf, dt=args.dt_ctrl)
    
    ctrl_err = [np.pi - args.theta_init]
    ctrl_sig = [0]

    for _ in range(1, int(args.t_max/args.dt)):
        ctrl_err.append((np.pi - (plant.pend.theta[-1] % (2*np.pi))) + plant.cart.vel[-1] * 0.05)
        if plant.cart.t[-1]>=(pid.t[-1]+args.dt_ctrl-args.dt):
            pid.forward(ctrl_err[-1])
        ctrl_sig.append(pid.sig_out[-1])
        plant.forward(ctrl_sig[-1])

    fig, ax = plt.subplots(1,2,figsize=(12,6))
    ax[0].plot(plant.pend.t, ctrl_err, label='error')
    ax[0].plot(plant.pend.t, plant.pend.theta, label='angle')
    ax[0].grid(True)
    ax[0].set_xlabel('time (s)')
    ax[0].set_ylabel('rad')
    ax[0].set_title('Pendulum angle (rad)')
    ax[0].legend()
    ax[1].plot(plant.cart.t, plant.cart.pos)
    ax[1].grid(True)
    ax[1].set_xlabel('time (s)')
    ax[1].set_ylabel('pos (m)')
    ax[1].set_title('Cart position (m)')
    plt.show()

if __name__ == '__main__':
    main()