import asyncio
import os
import yaml
import threading

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from bleak import BleakScanner
from ament_index_python.packages import get_package_share_directory

class DroidBeaconMonitor(Node):
    def __init__(self):
        super().__init__("droid_beacon_monitor")

        # Load config YAML from package share
        share_dir = get_package_share_directory('droid_beacon_monitor')
        config_file = os.path.join(share_dir, 'config', 'config.yaml')
        with open(config_file, 'r') as f:
            cfg = yaml.safe_load(f)

        # Extract settings
        self.rssi_threshold = cfg.get('rssi_threshold', -70)
        self.scan_interval  = cfg.get('scan_interval', 2.0)
        self.location_map   = cfg.get('locations', {})
        self.output_topic   = cfg.get('output_topic', '/strongest_location_beacon')

        if not isinstance(self.location_map, dict):
            self.get_logger().warning(
                "locations config is not a dict; falling back to empty map."
            )
            self.location_map = {}

        # ROS publisher
        self.publisher = self.create_publisher(String, self.output_topic, 10)
        self.get_logger().info(
            f"Publishing strongest location beacon on {self.output_topic}, "
            f"RSSI threshold {self.rssi_threshold} dBm"
        )

        self._last_published = None

        # Start BLE scanner in its own thread / asyncio loop
        thread = threading.Thread(target=self._scanner_thread, daemon=True)
        thread.start()

    def _scanner_thread(self):
        # Each thread needs its own asyncio loop
        asyncio.run(self._scanner_loop())

    async def _scanner_loop(self):
        while rclpy.ok():
            try:
                devices = await BleakScanner.discover(return_adv=True, timeout=1.5)
                strongest = None  # (rssi, name)
                for dev, adv in devices.values():
                    # Get RSSI
                    if hasattr(adv, "rssi") and adv.rssi is not None:
                        rssi_val = adv.rssi
                    else:
                        rssi_val = dev.metadata.get("rssi")

                    for data in adv.manufacturer_data.values():
                        if len(data) < 3:
                            continue
                        # Correct type index
                        if data[0] != 0x0A:
                            continue

                        loc_id = data[2]
                        name = self.location_map.get(loc_id)
                        if not name or rssi_val is None or rssi_val < self.rssi_threshold:
                            continue

                        if strongest is None or rssi_val > strongest[0]:
                            strongest = (rssi_val, name)

                if strongest:
                    rssi, name = strongest
                    if name != self._last_published:
                        msg = String()
                        msg.data = name
                        self.publisher.publish(msg)
                        self.get_logger().info(
                            f"Published strongest location '{name}' at {rssi} dBm"
                        )
                        self._last_published = name
                else:
                    self._last_published = None

            except Exception as e:
                self.get_logger().error(f"Scanner exception: {e}")

            await asyncio.sleep(self.scan_interval)

def main():
    rclpy.init()
    node = DroidBeaconMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
