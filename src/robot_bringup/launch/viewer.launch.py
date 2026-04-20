"""
viewer.launch.py — Device 2 (Viewer) launch file.

Starts only RViz2 and an optional teleop key node.
All topics (/camera/image_raw, /odom, /scan, /tf) come from Device 1 via DDS.

Run AFTER setting:
  export ROS_DOMAIN_ID=42
  export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
  export FASTRTPS_DEFAULT_PROFILES_FILE=~/fastdds_lan.xml
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    robot_desc_pkg = get_package_share_directory('robot_description')

    # RViz config — reuse the existing one from robot_description if present,
    # otherwise RViz will open with default layout.
    rviz_config_candidates = [
        os.path.join(robot_desc_pkg, 'config', 'surveillance.rviz'),
        os.path.join(robot_desc_pkg, 'config', 'robot.rviz'),
    ]
    rviz_config = next((p for p in rviz_config_candidates if os.path.exists(p)), '')

    rviz_args = ['-d', rviz_config] if rviz_config else []

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=rviz_args,
        output='screen',
        # Device 2 is NOT running the simulation, so use_sim_time=False
        # unless Device 1 is publishing /clock and you also subscribe to it.
        parameters=[{'use_sim_time': False}],
    )

    # Optional: keyboard teleop so Device 2 can drive the robot
    teleop = Node(
        package='teleop_twist_keyboard',
        executable='teleop_twist_keyboard',
        name='teleop_keyboard',
        output='screen',
        remappings=[('/cmd_vel', '/cmd_vel')],
        prefix='xterm -e',   # Opens in a separate terminal window
    )

    return LaunchDescription([
        rviz,
        # Uncomment the line below to also launch keyboard teleop:
        # teleop,
    ])
