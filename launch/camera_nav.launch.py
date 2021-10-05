import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, GroupAction
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import ThisLaunchFileDir
from launch_ros.actions import Node
from launch_ros.actions import PushRosNamespace
import yaml


def generate_launch_description():
    def generate_launch_description():
    some_package = 'ucsd_robocar_nav_pkg'
    some_launch = 'all_components.launch.py'

    ld = LaunchDescription()
    counter_launch = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory(some_package),
                    some_launch)
            )
        )
    ld.add_action(counter_launch)
    return ld

    return ld
