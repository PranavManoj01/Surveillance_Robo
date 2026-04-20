"""
surveillance.launch.py — Full system launch for the surveillance robot.

Start order:
  t=0s   Gazebo simulation (robot_description + ros_gz_bridge)
  t=5s   odom_tf broadcaster + scan_relay (need /odom and /scan from Gazebo)
  t=8s   Nav2 (needs TF tree to be stable)
  t=30s  Patrol node (waits for Nav2 to become active internally, but give
          lifecycle manager time to finish before the action client connects)
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    bringup_pkg = get_package_share_directory('robot_bringup')

    # ── Gazebo + RSP + bridge ────────────────────────────────────────────────
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(bringup_pkg, 'launch', 'gazebo.launch.py')
        )
    )

    # ── TF helpers (need /odom and /scan from Gazebo bridge) ─────────────────
    odom_tf = Node(
        package='robot_sensors',
        executable='odom_tf',
        name='odom_tf_broadcaster',
        parameters=[{'use_sim_time': True}],
        output='screen',
    )

    scan_relay = Node(
        package='robot_sensors',
        executable='scan_relay',
        name='scan_relay',
        parameters=[{'use_sim_time': True}],
        output='screen',
    )

    # ── Nav2 stack ────────────────────────────────────────────────────────────
    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(bringup_pkg, 'launch', 'nav2.launch.py')
        )
    )

    # ── Autonomous patrol ─────────────────────────────────────────────────────
    patrol = Node(
        package='robot_sensors',
        executable='patrol',
        name='patrol_node',
        parameters=[{'use_sim_time': True}],
        output='screen',
    )

    return LaunchDescription([
        # t=0: Gazebo
        gazebo,

        # t=5: TF helpers (bridge is up by t=3, give a small extra margin)
        TimerAction(period=5.0, actions=[odom_tf, scan_relay]),

        # t=15: Nav2 (Gazebo on WSL2 needs ~10-15s for physics to start
        #         publishing /odom; costmap will poll for TF until it arrives)
        TimerAction(period=15.0, actions=[nav2]),

        # t=50: Patrol (Nav2 activation takes ~20-30s after it starts;
        #         patrol.wait_for_server() handles any remaining delay)
        TimerAction(period=50.0, actions=[patrol]),
    ])
