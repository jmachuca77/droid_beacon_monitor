from setuptools import setup

package_name = "droid_beacon_monitor"

setup(
    name=package_name,
    version="0.1.0",
    # where to find the package modules:
    package_dir={"": "src"},
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/config", ["config/config.yaml"]),
        ("share/" + package_name + "/launch", ["launch/monitor.launch.py"]),
    ],
    install_requires=["bleak>=0.20.0"],
    zip_safe=False,
    author="Jaime Machuca",
    author_email="jaime@example.com",
    description="Monitor Galaxy's Edge location BLE beacons and publish strongest location name above threshold.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "monitor_node = droid_beacon_monitor.monitor_node:main",
        ],
    },
)
