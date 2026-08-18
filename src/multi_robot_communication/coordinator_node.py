"""
coordinator_node.py

Subscribes to the OTHER robot's shared pose/goal topics and reacts --
e.g. avoiding planning through the other robot's current position, or
yielding right-of-way in a shared corridor. This is the payoff of the
namespacing design: each robot's coordinator only needs to know about
the small, deliberate set of shared topics, not the other robot's
full internal state.
"""

import math

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import PoseStamped

POSE_QOS = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    history=HistoryPolicy.KEEP_LAST,
    depth=1,
)

YIELD_DISTANCE_M = 1.0


class CoordinatorNode(Node):
    def __init__(self):
        super().__init__('coordinator_node')

        self.declare_parameter('this_robot', 'robot1')
        self.declare_parameter('other_robot', 'robot2')
        self.this_robot = self.get_parameter('this_robot').value
        self.other_robot = self.get_parameter('other_robot').value

        self._own_pose = None
        self._other_pose = None

        self.own_pose_sub = self.create_subscription(
            PoseStamped, f'/shared/{self.this_robot}_pose', self._own_pose_cb, POSE_QOS
        )
        self.other_pose_sub = self.create_subscription(
            PoseStamped, f'/shared/{self.other_robot}_pose', self._other_pose_cb, POSE_QOS
        )

        self.get_logger().info(
            f'{self.this_robot} coordinator watching {self.other_robot} for proximity yielding.'
        )

    def _own_pose_cb(self, msg: PoseStamped):
        self._own_pose = msg.pose.position
        self._check_proximity()

    def _other_pose_cb(self, msg: PoseStamped):
        self._other_pose = msg.pose.position
        self._check_proximity()

    def _check_proximity(self):
        if self._own_pose is None or self._other_pose is None:
            return

        dist = math.hypot(
            self._own_pose.x - self._other_pose.x,
            self._own_pose.y - self._other_pose.y,
        )
        if dist < YIELD_DISTANCE_M:
            self.get_logger().warn(
                f'{self.other_robot} is {dist:.2f}m away -- within yield distance.'
                # In a full implementation this would trigger a yield/pause
                # behavior via the local Nav2 stack rather than just logging.
            )


def main():
    rclpy.init()
    node = CoordinatorNode()
    rclpy.spin(node)


if __name__ == '__main__':
    main()
