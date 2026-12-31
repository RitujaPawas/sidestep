"""Start the viewer and tracker, then play the video."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, RegisterEventHandler
from launch.event_handlers import OnProcessIO
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

PKG = 'person_tracking'


def generate_launch_description():
    rate = ParameterValue(LaunchConfiguration('rate'), value_type=float)

    tracker = Node(package=PKG, executable='yolo_tracker', output='screen',
                   parameters=[{'weights': LaunchConfiguration('weights')}])
    viewer = Node(package=PKG, executable='viewer', output='screen',
                  parameters=[{'output': LaunchConfiguration('output'),
                               'fps': rate}])
    publisher = Node(package=PKG, executable='image_pub', output='screen',
                     parameters=[{'source': LaunchConfiguration('source'),
                                  'rate': rate}])

    # Start the video only once the tracker says it is ready
    started = []

    def start_video(event):
        if b'tracker ready' in event.text and not started:
            started.append(True)
            return [publisher]

    return LaunchDescription([
        DeclareLaunchArgument('source',
                              default_value='~/test_videos/mot17-09.mp4'),
        DeclareLaunchArgument('output',
                              default_value='~/test_videos/tracks.mp4'),
        DeclareLaunchArgument('rate', default_value='10.0'),
        DeclareLaunchArgument('weights', default_value='yolo11l.pt'),
        viewer,
        tracker,
        RegisterEventHandler(OnProcessIO(target_action=tracker,
                                         on_stdout=start_video,
                                         on_stderr=start_video)),
    ])