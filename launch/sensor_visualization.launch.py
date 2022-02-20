from launch import LaunchDescription
from launch_ros.actions import Node
import os

def generate_launch_description():

    pkg_name = 'ucsd_robocar_nav2_pkg'
    pkg_dir = '/home/projects/ros2_ws/src/ucsd_robocar_hub2/ucsd_robocar_nav2_pkg/rviz'
    config_file = 'sensor_visualization.rviz'
    
    config = os.path.join(
        get_package_share_directory(lane_detection2_package),
        'config',
        config_file)
    ld = LaunchDescription()
    rviz2_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', [config]])

    ld.add_action(rviz2_node)
    return ld
