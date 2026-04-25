#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Launch file for the QR detector node."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.descriptions import ParameterValue
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    image_topic_arg = DeclareLaunchArgument(
        'image_topic', default_value='/camera/color/image_raw',
        description='Image topic from Realsense camera'
    )

    display_arg = DeclareLaunchArgument(
        'display', default_value='false',
        description='Whether to show annotated OpenCV window'
    )

    config_file_arg = DeclareLaunchArgument(
        'config_file', default_value=os.path.join(
            get_package_share_directory('ros2_qr_tracker'), 'config', 'qr_config.json'
        ),
        description='Path to QR preset config json'
    )

    publish_annotated_arg = DeclareLaunchArgument(
        'publish_annotated', default_value='true',
        description='Whether to publish annotated image to qr_detector/annotated for RViz viewing'
    )

    use_viewer_arg = DeclareLaunchArgument(
        'use_viewer', default_value='true',
        description='Start a separate viewer node to display annotated image via OpenCV'
    )

    node = Node(
        package='ros2_qr_tracker',
        executable='qr_detector',
        name='qr_detector',
        output='screen',
        parameters=[{
            'image_topic': LaunchConfiguration('image_topic'),
            'config_file': LaunchConfiguration('config_file'),
            # Ensure bool type even when passed as string from CLI
            'display': ParameterValue(LaunchConfiguration('display'), value_type=bool),
            'publish_annotated': ParameterValue(LaunchConfiguration('publish_annotated'), value_type=bool),
        }]
    )

    viewer = Node(
        package='ros2_qr_tracker',
        executable='qr_viewer',
        name='qr_viewer',
        output='screen',
        parameters=[{
            'image_topic': '/qr_detector/annotated'
        }]
    )

    ld = [
        image_topic_arg,
        display_arg,
        config_file_arg,
        publish_annotated_arg,
        use_viewer_arg,
        node,
    ]

    # Always start viewer for now to ensure window appears
    ld.append(viewer)

    return LaunchDescription(ld)
