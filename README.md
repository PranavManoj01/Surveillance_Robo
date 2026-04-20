# Surveillance Robot — ROS 2 Jazzy / Gazebo Harmonic

A differential-drive surveillance robot simulation featuring autonomous patrol, LIDAR-based obstacle avoidance, live camera feed, and a web dashboard.  Built on **ROS 2 Jazzy** + **Gazebo Harmonic** running on Ubuntu 24.04 (WSL2).

---

## Features

| Feature | Details |
|---|---|
| Gazebo simulation | 10 × 10 m walled room, Harmonic physics |
| Differential drive | Controlled via `/cmd_vel` (ros_gz_bridge) |
| LIDAR | 360° scan → `/scan` → `/scan_fixed` (corrected frame) |
| Camera | Front-facing camera → `/camera/image_raw` |
| Autonomous patrol | Nav2 NavigateToPose between 4 corner waypoints |
| Web dashboard | Live video + teleoperation via browser |
| Keyboard teleop | `teleop_twist_keyboard` |

---

## Repository layout

```
src/
  robot_bringup/          # Launch files, worlds, Nav2 config, web dashboard
    launch/
      gazebo.launch.py    # Gazebo + RSP + ros_gz_bridge
      nav2.launch.py      # Nav2 bringup (AMCL, planner, controller …)
      surveillance.launch.py  # UNIFIED — starts everything in order
    config/
      nav2_params.yaml
      navigate_to_pose_bt.xml
      map.yaml / map.pgm
    worlds/
      surveillance_world.sdf

  robot_description/      # URDF/xacro for the robot
    urdf/
      surveillance_robot.urdf.xacro

  robot_sensors/          # Python nodes
    robot_sensors/
      camera_processor.py # Detects motion in camera feed
      patrol.py           # Sends NavigateToPose goals in a loop
      odom_tf.py          # Republishes /odom as odom→base_footprint TF
      scan_relay.py       # Republishes /scan as /scan_fixed (frame fix)
```

---

## Prerequisites

```bash
# ROS 2 Jazzy
sudo apt install ros-jazzy-desktop

# Gazebo Harmonic
sudo apt install ros-jazzy-ros-gz

# Nav2
sudo apt install ros-jazzy-navigation2 ros-jazzy-nav2-bringup

# ROS bridge (web dashboard)
sudo apt install ros-jazzy-rosbridge-suite ros-jazzy-web-video-server

# Teleop
sudo apt install ros-jazzy-teleop-twist-keyboard
```

---

## Build

```bash
cd /path/to/Surveillance_Robo
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
```

---

## Multi-Device Setup

This project supports running across two devices on the same network:
- **Device 1 (Controller):** Runs Gazebo + all ROS2 nodes
- **Device 2 (Viewer):** Visualizes camera feed, LIDAR, and optionally controls the robot

See **[MULTI_DEVICE_SETUP.md](MULTI_DEVICE_SETUP.md)** for complete instructions.

Quick start:
```bash
# Device 1 (WSL2)
./device1_setup.sh
source ~/device1_env.sh
ros2 launch robot_bringup surveillance.launch.py

# Device 2 (after editing device2_setup.sh with IPs)
./device2_setup.sh
source ~/device2_env.sh
ros2 launch robot_bringup viewer.launch.py
```

---

## Run (Single Device)

### Option A — Unified launch (recommended)

Starts Gazebo, TF helpers, Nav2, and autonomous patrol in the correct order:

```bash
ros2 launch robot_bringup surveillance.launch.py
```

The patrol node begins navigating after ~30 s once Nav2 is fully active.

### Option B — Step by step (for debugging)

**Terminal 1 — Gazebo**
```bash
ros2 launch robot_bringup gazebo.launch.py
```

**Terminal 2 — TF helpers** (wait ~5 s for Gazebo bridge to start)
```bash
ros2 run robot_sensors odom_tf &
ros2 run robot_sensors scan_relay
```

**Terminal 3 — Nav2**
```bash
ros2 launch robot_bringup nav2.launch.py
# Wait for: "lifecycle_manager_navigation: Managed nodes are active"
```

**Terminal 4 — Patrol**
```bash
ros2 run robot_sensors patrol
```

### Keyboard teleop (optional, instead of patrol)

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

### Web dashboard

Open `src/robot_bringup/web_dashboard/index.html` in a browser after rosbridge and web_video_server are running.

---

## Architecture

```
Gazebo Harmonic
  │  /odom (nav_msgs/Odometry)
  │  /scan  (sensor_msgs/LaserScan)
  │  /cmd_vel (geometry_msgs/Twist)
  │  /clock
  └─ ros_gz_bridge

odom_tf broadcaster
  /odom → TF: odom → base_footprint

scan_relay
  /scan → /scan_fixed  (frame_id corrected to 'lidar_link')

Nav2 stack
  AMCL   ← /scan_fixed  → map → base_footprint TF
  Planner + Controller ← costmaps ← /scan
  bt_navigator → NavigateToPose action server

patrol node
  → NavigateToPose goals: (3,3) (3,-3) (-3,-3) (-3,3) → loop
```

---

## Known issues / notes

- **WSL2 display**: set `export DISPLAY=:0` and start an X server (VcXsrv / WSLg) before launching Gazebo.
- **Nav2 Jazzy bt_navigator**: the `nav2_compute_path_to_pose_action_bt_node` plugin is **not** listed in `plugin_lib_names` because `NavigateToPoseNavigator` auto-registers it in Jazzy — listing it twice causes "ID already registered" errors.
- **odom→base_footprint TF**: Gazebo's diff-drive plugin publishes `/odom` but not the corresponding TF in all configurations; `odom_tf.py` bridges this gap.
- **scan frame**: Gazebo may publish `/scan` with a frame that doesn't match the URDF link name; `scan_relay.py` corrects it to `lidar_link` for AMCL.

---

## License

MIT
