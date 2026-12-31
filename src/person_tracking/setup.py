import os
from glob import glob

from setuptools import find_packages, setup


package_name = 'person_tracking'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),glob('launch/*launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='maintainer',
    maintainer_email='maintainer@example.com',
    description='ROS 2 nodes for detecting and tracking people.',
    license='AGPL-3.0-only',
    entry_points={
        'console_scripts': [
            'talker = person_tracking.publisher_node:main',
            'listener = person_tracking.subscriber_node:main',
            'image_pub = person_tracking.image_publisher:main',
            'image_proc = person_tracking.image_processor:main',
            'detector = person_tracking.detector_node:main',
            'tracker = person_tracking.tracker_node:main',
            'viewer = person_tracking.track_viewer:main',
            'yolo_tracker = person_tracking.yolo_tracker_node:main',
        ],
    },
)
