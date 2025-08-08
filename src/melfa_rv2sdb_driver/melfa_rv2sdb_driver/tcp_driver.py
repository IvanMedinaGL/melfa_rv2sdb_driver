#!/usr/bin/env python3
"""
MELFA RV-2SDB TCP/IP Driver for ROS 2
Connects to the robot at 192.168.0.20 and provides basic communication
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import Header
import socket
import threading
import time
import math


class MelfaRV2SDBDriver(Node):
    def __init__(self):
        super().__init__('melfa_rv2sdb_driver')
        
        # Robot connection parameters
        self.robot_ip = '192.168.0.20'
        self.robot_port = 10001  # Puerto estándar para MELFA
        
        # Robot state variables
        self.joint_positions = [0.0] * 5  # 5 joints for RV-2SDB
        self.joint_names = ['joint_1', 'joint_2', 'joint_3', 'joint_4', 'joint_5']
        
        # Initialize socket
        self.socket = None
        self.connected = False
        
        # ROS 2 publishers
        self.joint_state_pub = self.create_publisher(
            JointState, 
            '/melfa_rv2sdb/joint_states', 
            10
        )
        
        self.pose_pub = self.create_publisher(
            PoseStamped,
            '/melfa_rv2sdb/end_effector_pose',
            10
        )
        
        # ROS 2 subscribers
        self.joint_command_sub = self.create_subscription(
            JointState,
            '/melfa_rv2sdb/joint_commands',
            self.joint_command_callback,
            10
        )
        
        # Timer for publishing joint states
        self.timer = self.create_timer(0.1, self.publish_joint_states)  # 10 Hz
        
        # Connection thread
        self.connection_thread = threading.Thread(target=self.connect_to_robot)
        self.connection_thread.daemon = True
        self.connection_thread.start()
        
        self.get_logger().info('MELFA RV-2SDB Driver initialized')
        
    def connect_to_robot(self):
        """Attempt to connect to the robot via TCP/IP"""
        while rclpy.ok():
            try:
                if not self.connected:
                    self.get_logger().info(f'Attempting to connect to robot at {self.robot_ip}:{self.robot_port}')
                    self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    self.socket.settimeout(5.0)
                    self.socket.connect((self.robot_ip, self.robot_port))
                    self.connected = True
                    self.get_logger().info('Successfully connected to MELFA robot!')
                    
                    # Start communication loop
                    self.communication_loop()
                    
            except socket.error as e:
                self.get_logger().warn(f'Failed to connect to robot: {e}')
                self.connected = False
                if self.socket:
                    self.socket.close()
                time.sleep(5.0)  # Wait before retry
                
    def communication_loop(self):
        """Main communication loop with the robot"""
        while self.connected and rclpy.ok():
            try:
                # Send position request command (example MELFA command)
                command = "1;1;EXECJP\r\n"  # Basic joint position request
                self.socket.send(command.encode())
                
                # Receive response
                response = self.socket.recv(1024).decode().strip()
                
                if response:
                    self.parse_robot_response(response)
                    
                time.sleep(0.05)  # 20 Hz communication rate
                
            except socket.error as e:
                self.get_logger().error(f'Communication error: {e}')
                self.connected = False
                break
                
    def parse_robot_response(self, response):
        """Parse response from robot and update joint positions"""
        try:
            # This is a simplified parser - you'll need to adapt based on actual MELFA protocol
            # MELFA typically sends joint angles in degrees
            parts = response.split(',')
            if len(parts) >= 5:
                # Convert degrees to radians
                self.joint_positions = [math.radians(float(part)) for part in parts[:5]]
        except (ValueError, IndexError) as e:
            self.get_logger().debug(f'Failed to parse robot response: {e}')
            
    def publish_joint_states(self):
        """Publish current joint states"""
        msg = JointState()
        msg.header = Header()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'base_link'
        
        msg.name = self.joint_names
        msg.position = self.joint_positions
        msg.velocity = [0.0] * len(self.joint_names)
        msg.effort = [0.0] * len(self.joint_names)
        
        self.joint_state_pub.publish(msg)
        
    def joint_command_callback(self, msg):
        """Handle incoming joint commands"""
        if not self.connected:
            self.get_logger().warn('Cannot send commands - robot not connected')
            return
            
        try:
            # Convert joint positions to degrees (MELFA expects degrees)
            joint_degrees = [math.degrees(pos) for pos in msg.position]
            
            # Create MELFA movement command (simplified example)
            command = f"1;1;MOVJ {','.join(map(str, joint_degrees))}\r\n"
            
            self.socket.send(command.encode())
            self.get_logger().info(f'Sent joint command: {joint_degrees}')
            
        except Exception as e:
            self.get_logger().error(f'Failed to send joint command: {e}')
            
    def destroy_node(self):
        """Cleanup when node is destroyed"""
        self.connected = False
        if self.socket:
            self.socket.close()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    
    try:
        driver = MelfaRV2SDBDriver()
        rclpy.spin(driver)
    except KeyboardInterrupt:
        pass
    finally:
        if 'driver' in locals():
            driver.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
