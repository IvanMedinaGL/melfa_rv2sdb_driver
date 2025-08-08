#!/usr/bin/env python3

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    # Launch arguments
    robot_ip_arg = DeclareLaunchArgument(
        'robot_ip',
        default_value='192.168.0.20',
        description='IP address of the MELFA robot'
    )
    
    # TCP Driver node
    tcp_driver_node = Node(
        package='melfa_rv2sdb_driver',
        executable='tcp_driver',
        name='melfa_tcp_driver',
        output='screen',
        parameters=[{
            'robot_ip': LaunchConfiguration('robot_ip')
        }]
    )
    
    # Robot State Publisher (for real robot)
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': {'use_sim_time': False}
        }]
    )
    
    return LaunchDescription([
        robot_ip_arg,
        tcp_driver_node,
        robot_state_publisher_node
    ])
