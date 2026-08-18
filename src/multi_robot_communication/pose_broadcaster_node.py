"""
pose_broadcaster_node.py

Republishes this robot's local AMCL pose onto a SHARED (non-namespaced)
topic that other robots on the network can subscribe to. This is the
one deliberate "hole" in an otherwise fully-namespaced robot stack --
everything else stays under /robotN/..., but pose (and, in
coordinator_node.py, goals) are the explicit cross-robot "public API".
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import PoseWithCovarianceStamped, PoseStamped

# Best-effort, small history: a missed pose update is fine, the next
# one arrives soon -- prioritize low latency over guaranteed delivery.
POSE_QOS = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    history=HistoryPolicy.KEEP_LAST,
    depth=1,
)


class PoseBroadcasterNode(Node):
    def __init__(self):
        super().__init__('pose_broadcaster_node')

        self.declare_parameter('robot_name', 'robot1')
        self.robot_name = self.get_parameter('robot_name').value

        # Subscribes to THIS robot's local (namespaced) AMCL pose...
        self.local_pose_sub = self.create_subscription(
            PoseWithCovarianceStamped, 'amcl_pose', self._pose_callback, 10
        )
        # ...and republishes it on the SHARED cross-robot topic.
        self.shared_pose_pub = self.create_publisher(
            PoseStamped, f'/shared/{self.robot_name}_pose', POSE_QOS
        )

        self.get_logger().info(
            f'Broadcasting {self.robot_name} pose on /shared/{self.robot_name}_pose'
        )

    def _pose_callback(self, msg: PoseWithCovarianceStamped):
        shared_msg = PoseStamped()
        shared_msg.header = msg.header
        shared_msg.pose = msg.pose.pose
        self.shared_pose_pub.publish(shared_msg)


def main():
    rclpy.init()
    node = PoseBroadcasterNode()
    rclpy.spin(node)


if __name__ == '__main__':
    main()
