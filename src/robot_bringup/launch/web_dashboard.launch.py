from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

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

    return LaunchDescription([
        rosbridge,
        video_server,
    ])
