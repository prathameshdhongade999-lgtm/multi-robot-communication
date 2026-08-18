"""Launch robot1's full stack under the /robot1 namespace, plus its
shared-topic pose broadcaster and coordinator."""

from launch import LaunchDescription
from launch_ros.actions import Node, PushRosNamespace
from launch.actions import GroupAction


def generate_launch_description():
    namespaced_group = GroupAction([
        PushRosNamespace('robot1'),
        # Robot1's own navigation stack, sensors, etc. would be included
        # here, fully namespaced under /robot1/... automatically.
    ])

    pose_broadcaster = Node(
        package='multi_robot_communication',
        executable='pose_broadcaster_node',
        parameters=[{'robot_name': 'robot1'}],
    )

    coordinator = Node(
        package='multi_robot_communication',
        executable='coordinator_node',
        parameters=[{'this_robot': 'robot1', 'other_robot': 'robot2'}],
    )

    return LaunchDescription([namespaced_group, pose_broadcaster, coordinator])
