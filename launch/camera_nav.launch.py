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
    nav_package = 'ucsd_robocar_nav2_pkg'
    lane_detection2_package = 'ucsd_robocar_lane_detection2_package_pkg'
    all_components_launch = 'all_components.launch.py'
    calibration_file = 'ros_racer_calibration.yaml'
    ld_node_name = 'lane_detection_node'
    lg_node_name = 'lane_guidance_node'

    ld = LaunchDescription()
    components_launch = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory(nav_package),
                    all_components_launch)
            )
        )

    config = os.path.join(
        get_package_share_directory(nav_package),
        'config',
        calibration_file)

    lane_detection_node = Node(
        package=lane_detection2_package,
        executable=ld_node_name,
        output='screen',
        parameters=[config])

    lane_guidance_node = Node(
        package=lane_detection2_package,
        executable=lg_node_name,
        output='screen',
        parameters=[config])


    ld.add_action(components_launch)
    ld.add_action(lane_detection_node)
    ld.add_action(lane_guidance_node)
    return ld
