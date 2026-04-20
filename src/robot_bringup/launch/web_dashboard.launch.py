import os
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():

    dashboard_dir = os.path.join(
        get_package_share_directory('robot_bringup'),
        'web_dashboard'
    )

    # rosbridge — lets browser talk to ROS via WebSocket
    rosbridge = Node(
        package='rosbridge_server',
        executable='rosbridge_websocket',
        parameters=[{'port': 9090}]
    )

    # web_video_server — streams camera feed over HTTP
    video_server = Node(
        package='web_video_server',
        executable='web_video_server',
        parameters=[{'port': 8080}]
    )

    # HTTP server — serves the dashboard HTML to any device on the network
    http_server = ExecuteProcess(
        cmd=['python3', '-m', 'http.server', '8000', '--directory', dashboard_dir],
        output='screen'
    )

    return LaunchDescription([
        rosbridge,
        video_server,
        http_server,
    ])
