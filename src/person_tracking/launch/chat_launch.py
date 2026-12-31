"""Start a listener and two talkers, one of them on a different topic."""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='person_tracking',
            executable='talker',
            name='minimal_publisher',
            output='screen',
        ),
        Node(
            package='person_tracking',
            executable='listener',
            name='minimal_subscriber',
            output='screen',
        ),
        Node(
            package='person_tracking',
            executable='talker',
            name='second_publisher',
            output='screen',
            remappings=[('my_topic', 'other_topic')],
        ),
    ])
    