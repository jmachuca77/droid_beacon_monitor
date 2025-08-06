#!/usr/bin/env python3
import asyncio
import os
import yaml
from bleak import BleakScanner

# Locate config relative to this script's directory
SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
CONFIG_PATH = os.path.abspath(os.path.join(SCRIPT_DIR, "config", "config.yaml"))

# Load YAML config
with open(CONFIG_PATH, "r") as f:
    cfg = yaml.safe_load(f)

RSSI_THRESHOLD = cfg.get("rssi_threshold", -30)
SCAN_INTERVAL  = cfg.get("scan_interval", 0.5)
LOCATION_MAP   = cfg.get("locations", {})

async def scan_loop():
    last = None
    print(f"Starting standalone BLE scanner (RSSI ≥ {RSSI_THRESHOLD} dBm)")
    while True:
        try:
            devices = await BleakScanner.discover(return_adv=True, timeout=1.5)
            strongest = None  # (rssi, name)
            for dev, adv in devices.values():
                # Extract RSSI
                if hasattr(adv, "rssi") and adv.rssi is not None:
                    rssi_val = adv.rssi
                else:
                    rssi_val = dev.metadata.get("rssi")

                # Inspect every manufacturer-data payload
                for data in adv.manufacturer_data.values():
                    # Must have at least [type, length, loc_id]
                    if len(data) < 3:
                        continue
                    # data[0] == beacon type 0x0A?
                    if data[0] != 0x0A:
                        continue

                    loc_id = data[2]  # location ID byte
                    name = LOCATION_MAP.get(loc_id)
                    if not name or rssi_val is None or rssi_val < RSSI_THRESHOLD:
                        continue

                    if strongest is None or rssi_val > strongest[0]:
                        strongest = (rssi_val, name)

            # Print out changes
            if strongest:
                rssi, name = strongest
                if name != last:
                    print(f"[{rssi} dBm] → {name}")
                    last = name
            else:
                if last is not None:
                    print("No beacon above threshold.")
                    last = None

        except Exception as e:
            print(f"Scanner exception: {e}")

        await asyncio.sleep(SCAN_INTERVAL)

if __name__ == "__main__":
    asyncio.run(scan_loop())
