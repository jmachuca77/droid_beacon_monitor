# droid_beacon_monitor

## Overview

`droid_beacon_monitor` is a ROS 2 package designed to run on a Raspberry Pi 5 with no additional hardware. It scans for Galaxy's Edge location BLE beacons, selects the strongest one above a configurable RSSI threshold, and publishes its human-readable name as a std_msgs/String on a ROS 2 topic.

## Features

- BLE scanning for location beacons (manufacturer ID 0x0183, type 0x0A)
- Filters by RSSI threshold (configurable)
- Publishes the location with the highest RSSI above threshold
- YAML configuration
- Pure software; uses built-in Bluetooth adapter

## Installation and Build

1. Install system prerequisites and ensure Bluetooth is enabled:

   ```bash
   sudo apt update
   sudo apt install -y python3-pip python3-venv bluez
   sudo systemctl enable --now bluetooth
   ```

2. Source your ROS2 installation (example for Humble):

   ```bash
   source /opt/ros/humble/setup.bash
   ```

3. Place this package in a ROS2 workspace, then build:

   ```bash
   mkdir -p ~/ros2_ws/src
   cp -r droid_beacon_monitor ~/ros2_ws/src/
   cd ~/ros2_ws
   colcon build --packages-select droid_beacon_monitor
   source install/setup.bash
   ```

4. Run the node via launch:

   ```bash
   ros2 launch droid_beacon_monitor monitor.launch.py
   ```

5. Echo the published location:

   ```bash
   ros2 topic echo /strongest_location_beacon
   ```
