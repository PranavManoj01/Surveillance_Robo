import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
import math

# Waypoints inside the 10x10 room (walls at ±5)
WAYPOINTS = [
    ( 3.0,  3.0, 0.0),
    ( 3.0, -3.0, 0.0),
    (-3.0, -3.0, 0.0),
    (-3.0,  3.0, 0.0),
]

def yaw_to_quaternion(yaw):
    return (0.0, 0.0, math.sin(yaw/2), math.cos(yaw/2))

class PatrolNode(Node):
    def __init__(self):
        super().__init__('patrol_node')
        self._client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self._waypoint_index = 0
        self.get_logger().info('Patrol node started — waiting for Nav2...')
        self._client.wait_for_server()
        self.get_logger().info('Nav2 ready — starting patrol!')
        self.send_next_waypoint()

    def send_next_waypoint(self):
        x, y, yaw = WAYPOINTS[self._waypoint_index]
        qx, qy, qz, qw = yaw_to_quaternion(yaw)

        goal = NavigateToPose.Goal()
        goal.pose = PoseStamped()
        goal.pose.header.frame_id = 'map'
        goal.pose.header.stamp = self.get_clock().now().to_msg()
        goal.pose.pose.position.x = x
        goal.pose.pose.position.y = y
        goal.pose.pose.orientation.x = qx
        goal.pose.pose.orientation.y = qy
        goal.pose.pose.orientation.z = qz
        goal.pose.pose.orientation.w = qw

        self.get_logger().info(
            f'Navigating to waypoint {self._waypoint_index + 1}/{len(WAYPOINTS)}: ({x}, {y})')

        future = self._client.send_goal_async(goal)
        future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        handle = future.result()
        if not handle.accepted:
            self.get_logger().warn('Goal rejected!')
            return
        handle.get_result_async().add_done_callback(self.result_callback)

    def result_callback(self, future):
        self.get_logger().info(
            f'Reached waypoint {self._waypoint_index + 1}!')
        self._waypoint_index = (self._waypoint_index + 1) % len(WAYPOINTS)
        self.send_next_waypoint()

def main(args=None):
    rclpy.init(args=args)
    node = PatrolNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
