from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='gas_sensor_py',
            executable='sensor_node',
        ),
        Node(
            package='gas_sensor_py',
            executable='analyzer_node',
            parameters=[{'threshold': 50.0}],
        ),
        Node(
            package='gas_sensor_py',
            executable='csv_logger_node',
        ),
    ])