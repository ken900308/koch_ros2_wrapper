import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # Locate the config file relative to the source directory
    package_share_directory = get_package_share_directory('koch_ros2_wrapper')
    config_file_path = os.path.join(package_share_directory,'config', 'single_arm.yaml')

    # Declare a launch argument to allow overriding the config file path
    config_file_arg = DeclareLaunchArgument(
        'arm_config_file',
        default_value=config_file_path,
        description='Path to the YAML configuration file for the robot arms'
    )

    # Define the node, using the config file path as a parameter
    node = Node(
        package='koch_ros2_wrapper',  # Replace with your package name
        executable='koch_follower_control',  # Replace with your node executable name
        name='koch_follower_control_node',
        parameters=[{'config_file': LaunchConfiguration('arm_config_file')}]
    )

    return LaunchDescription([
        config_file_arg,
        node
    ])