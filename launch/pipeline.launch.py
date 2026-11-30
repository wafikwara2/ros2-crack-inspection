import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    home = os.path.expanduser('~')
    image_dir = LaunchConfiguration('image_dir')
    model_path = LaunchConfiguration('model_path')
    rate_hz = LaunchConfiguration('rate_hz')
    blur = LaunchConfiguration('blur_threshold')
    conf = LaunchConfiguration('conf')

    return LaunchDescription([
        DeclareLaunchArgument('image_dir', default_value=os.path.join(home, 'test_images')),
        DeclareLaunchArgument('model_path', default_value=os.path.join(
            home, 'models/onnx_export_job/onnx_export_job/best.onnx')),
        DeclareLaunchArgument('rate_hz', default_value='2.0'),
        DeclareLaunchArgument('blur_threshold', default_value='100.0'),
        DeclareLaunchArgument('conf', default_value='0.25'),
        Node(package='crack_inspection', executable='image_publisher',
             name='image_publisher', output='screen',
             parameters=[{'image_dir': ParameterValue(image_dir, value_type=str),
                          'rate_hz': ParameterValue(rate_hz, value_type=float)}]),
        Node(package='crack_inspection', executable='quality_checker',
             name='quality_checker', output='screen',
             parameters=[{'blur_threshold': ParameterValue(blur, value_type=float)}]),
        Node(package='crack_inspection', executable='detector',
             name='detector', output='screen',
             parameters=[{'model_path': ParameterValue(model_path, value_type=str),
                          'conf': ParameterValue(conf, value_type=float)}]),
    ])
