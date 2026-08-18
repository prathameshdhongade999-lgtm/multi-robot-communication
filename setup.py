import os
from glob import glob
from setuptools import setup

package_name = 'multi_robot_communication'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Prathamesh Dhongade',
    maintainer_email='prathameshdhongade999@gmail.com',
    description='Multi-robot ROS2/DDS communication sharing maps, goals, and poses between robots.',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'pose_broadcaster_node = multi_robot_communication.pose_broadcaster_node:main',
            'coordinator_node = multi_robot_communication.coordinator_node:main',
        ],
    },
)
