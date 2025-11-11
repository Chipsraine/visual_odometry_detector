#!/usr/bin/env python3
"""
Launch файл для запуска детектора ArUco маркеров
"""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    """Генерация описания запуска"""
    
    # Аргументы командной строки
    marker_size_arg = DeclareLaunchArgument(
        'marker_size',
        default_value='0.07',
        description='Размер ArUco маркера в метрах'
    )
    
    publish_viz_arg = DeclareLaunchArgument(
        'publish_visualization',
        default_value='true',
        description='Публиковать изображение с визуализацией детекций'
    )
    
    camera_topic_arg = DeclareLaunchArgument(
        'camera_topic',
        default_value='/camera/image',
        description='Топик с изображением камеры'
    )
    
    # Нода детектора
    detector_node = Node(
        package='visual_odometry_detector',
        executable='beacon_detector_node',
        n='beacon_detector_node',
        output='screen',
        parameters=[{
            'marker_size': LaunchConfiguration('marker_size'),
            'publish_visualization': LaunchConfiguration('publish_visualization'),
            'camera_topic': LaunchConfiguration('camera_topic'),
            'camera_info_topic': '/camera/camera_info',
        }],
        emulate_tty=True,
    )
    
    return LaunchDescription([
        marker_size_arg,
        publish_viz_arg,
        camera_topic_arg,
        detector_node,
    ])
