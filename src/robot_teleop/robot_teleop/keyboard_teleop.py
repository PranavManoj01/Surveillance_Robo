import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys
import tty
import termios

BANNER = """
╔══════════════════════════════════╗
║   SURVEILLANCE ROBOT TELEOP      ║
╠══════════════════════════════════╣
║  w / s  : forward / backward     ║
║  a / d  : turn left / right      ║
║  space  : stop                   ║
║  q      : quit                   ║
╚══════════════════════════════════╝
"""

KEY_BINDINGS = {
    'w': (0.3,  0.0),
    's': (-0.3, 0.0),
    'a': (0.0,  0.5),
    'd': (0.0, -0.5),
    ' ': (0.0,  0.0),
}

class KeyboardTeleop(Node):
    def __init__(self):
        super().__init__('keyboard_teleop')
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.get_logger().info('Keyboard teleop started')
        print(BANNER)

    def get_key(self):
        tty.setraw(sys.stdin.fileno())
        key = sys.stdin.read(1)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN,
                          termios.tcgetattr(sys.stdin))
        return key

    def run(self):
        settings = termios.tcgetattr(sys.stdin)
        try:
            while rclpy.ok():
                key = self.get_key()
                twist = Twist()
                if key == 'q':
                    break
                elif key in KEY_BINDINGS:
                    linear, angular = KEY_BINDINGS[key]
                    twist.linear.x = linear
                    twist.angular.z = angular
                    self.publisher.publish(twist)
                    status = 'STOP' if key == ' ' else f'lin={linear} ang={angular}'
                    print(f'\r  [{key}] {status}      ', end='', flush=True)
        finally:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
            self.publisher.publish(Twist())

def main(args=None):
    rclpy.init(args=args)
    node = KeyboardTeleop()
    node.run()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
