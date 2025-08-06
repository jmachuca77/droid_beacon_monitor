from launch import LaunchDescription
from launch.actions import ExecuteProcess
import os
from ament_index_python.packages import get_package_share_directory
import sys

def generate_launch_description():
    # We load config from the package, but node code reads it itself.
    pkg_share = get_package_share_directory('droid_beacon_monitor')
    return LaunchDescription([
        ExecuteProcess(
            cmd=[
                sys.executable, '-m', 'droid_beacon_monitor.monitor_node'
            ],
            output='screen',
        )
    ])
