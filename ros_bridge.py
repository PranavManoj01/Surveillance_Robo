import asyncio, json, threading
import websockets
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

clients = set()
latest_odom = {}

class BridgeNode(Node):
    def __init__(self):
        super().__init__('simple_bridge')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(Odometry, '/odom', self.odom_cb, 10)

    def odom_cb(self, msg):
        global latest_odom
        latest_odom = {
            'x': msg.pose.pose.position.x,
            'y': msg.pose.pose.position.y,
            'lv': msg.twist.twist.linear.x,
            'av': msg.twist.twist.angular.z
        }

    def send_twist(self, lx, az):
        t = Twist()
        t.linear.x = float(lx)
        t.linear.y = 0.0
        t.linear.z = 0.0
        t.angular.x = 0.0
        t.angular.y = 0.0
        t.angular.z = float(az)
        self.pub.publish(t)

node = None

async def handler(ws):
    clients.add(ws)
    try:
        async for msg in ws:
            data = json.loads(msg)
            if data.get('op') == 'cmd':
                node.send_twist(data['lx'], data['az'])
    except:
        pass
    finally:
        clients.discard(ws)

async def odom_broadcast():
    while True:
        if clients and latest_odom:
            msg = json.dumps(latest_odom)
            await asyncio.gather(*[c.send(msg) for c in list(clients)], return_exceptions=True)
        await asyncio.sleep(0.1)

async def main():
    global node
    rclpy.init()
    node = BridgeNode()
    thread = threading.Thread(target=lambda: rclpy.spin(node), daemon=True)
    thread.start()
    async with websockets.serve(handler, '0.0.0.0', 9090):
        await odom_broadcast()

asyncio.run(main())
