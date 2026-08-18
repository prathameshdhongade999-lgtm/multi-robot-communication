"""Launch robot2's full stack under the /robot2 namespace, plus its
shared-topic pose broadcaster and coordinator."""

from launch import LaunchDescription
from launch_ros.actions import Node, PushRosNamespace
from launch.actions import GroupAction


def generate_launch_description():
    namespaced_group = GroupAction([
        PushRosNamespace('robot2'),
    ])

    pose_broadcaster = Node(
        package='multi_robot_communication',
        executable='pose_broadcaster_node',
        parameters=[{'robot_name': 'robot2'}],
    )

    coordinator = Node(
        package='multi_robot_communication',
        executable='coordinator_node',
        parameters=[{'this_robot': 'robot2', 'other_robot': 'robot1'}],
    )

    return LaunchDescription([namespaced_group, pose_broadcaster, coordinator])
