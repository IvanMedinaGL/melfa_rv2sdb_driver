from setuptools import setup, find_packages
import os
from glob import glob

package_name = 'melfa_rv2sdb_driver'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), 
         glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Ivan',
    maintainer_email='ivan@example.com',
    description='MELFA RV-2SDB TCP/IP Driver for ROS 2',
    license='MIT',
    entry_points={
        'console_scripts': [
            'tcp_driver = melfa_rv2sdb_driver.tcp_driver:main',
        ],
    },
)
