import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class CameraProcessor(Node):
    def __init__(self):
        super().__init__('camera_processor')
        self.bridge = CvBridge()
        self.subscription = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10)
        self.publisher = self.create_publisher(
            Image, '/camera/image_processed', 10)
        self.get_logger().info('Camera processor node started')

    def image_callback(self, msg):
        import datetime
        cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cv2.putText(cv_image, f'SURVEILLANCE: {timestamp}',
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.circle(cv_image, (610, 20), 8, (0, 0, 255), -1)
        cv2.putText(cv_image, 'REC', (575, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        processed_msg = self.bridge.cv2_to_imgmsg(cv_image, encoding='bgr8')
        processed_msg.header = msg.header
        self.publisher.publish(processed_msg)

def main(args=None):
    rclpy.init(args=args)
    node = CameraProcessor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
