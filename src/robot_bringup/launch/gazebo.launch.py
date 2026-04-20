import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import Command

def generate_launch_description():
    robot_desc_pkg = get_package_share_directory('robot_description')
    bringup_pkg    = get_package_share_directory('robot_bringup')
    world = os.path.join(bringup_pkg, 'worlds', 'surveillance_world.sdf')
    

    urdf = os.path.join(robot_desc_pkg, 'urdf', 'surveillance_robot.urdf.xacro')

    robot_description = Command(['xacro "', urdf, '"'])

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch', 'gz_sim.launch.py'
            )
        ]),
        launch_arguments={'gz_args': f'"{world}"'}.items()
    )

    rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description,
                     'use_sim_time': True}]
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
    '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
    '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
    '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
    '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
    '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
    '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
    '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
],
        parameters=[{'use_sim_time': True}]
    )

    return LaunchDescription([
        gazebo,
        rsp,
        TimerAction(period=3.0, actions=[bridge]),
    ])
