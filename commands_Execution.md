# Web Dashboard Setup - Step-by-Step

## Prerequisites Check

### Your Machine (Jazzy - Device 1)
```bash
# Check if required packages are installed
ros2 pkg list | grep rosbridge
ros2 pkg list | grep web_video_server

# If missing, install them:
sudo apt install ros-jazzy-rosbridge-suite ros-jazzy-web-video-server
```

### Your Friend's Machine (Humble - Device 2)
- Just needs a web browser (Chrome, Firefox, Edge, Safari)
- No ROS2 installation needed!

---

## Step 1: Get Your IP Address (Device 1)

```bash
# On your machine (WSL2), run:
hostname -I | awk '{print $1}'

# Example output: 172.28.45.12
# Write this down - your friend needs it!
```

---

## Step 2: Configure Windows Firewall (Device 1 - ONE TIME)

Open PowerShell as Administrator on Windows:

```powershell
# Allow web dashboard ports
New-NetFirewallRule -DisplayName "ROS2 Web Dashboard HTTP" -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow -Profile Any

New-NetFirewallRule -DisplayName "ROS2 Web Dashboard WebSocket" -Direction Inbound -Protocol TCP -LocalPort 9090 -Action Allow -Profile Any

New-NetFirewallRule -DisplayName "ROS2 Web Dashboard Video" -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow -Profile Any
```

---

## Step 3: Launch the Robot (Device 1)

Open WSL2 terminal:

```bash
# Navigate to workspace
cd ~/mar_project/Surveillance_Robo

# Source ROS2
source /opt/ros/jazzy/setup.bash
source install/setup.bash

# Launch the surveillance robot
ros2 launch robot_bringup surveillance.launch.py
```

**Wait for:**
- Gazebo window to open
- Robot visible in the simulation
- Nav2 messages showing "active"
- Patrol node starting (~50 seconds total)

---

## Step 4: Launch Web Dashboard (Device 1)

Open a NEW WSL2 terminal (keep the first one running):

```bash
# Navigate to workspace
cd ~/mar_project/Surveillance_Robo

# Source ROS2
source /opt/ros/jazzy/setup.bash
source install/setup.bash

# Launch web dashboard
ros2 launch robot_bringup web_dashboard.launch.py
```

**You should see:**
```
[INFO] [rosbridge_websocket]: Rosbridge WebSocket server started on port 9090
[INFO] [web_video_server]: Waiting for service calls...
Serving HTTP on 0.0.0.0 port 8000 (http://0.0.0.0:8000/) ...
```

---

## Step 5: Test Locally First (Device 1)

On your Windows machine, open a browser and go to:
```
http://localhost:8000
```

**You should see:**
- Green/black cyberpunk dashboard
- "CONNECTED" status (green dot)
- Live camera feed from Gazebo
- Drive controls (D-pad)
- Telemetry showing position/velocity

**Test the controls:**
- Click the ▲ button (robot should move forward in Gazebo)
- Click ■ to stop
- Try keyboard: W (forward), S (back), A (left), D (right), Space (stop)

---

## Step 6: Share with Your Friend (Device 2)

### Tell your friend:

**Your WSL2 IP:** (from Step 1, e.g., `172.28.45.12`)

**URL to open:** `http://172.28.45.12:8000`

---

## Step 7: Your Friend Opens Dashboard (Device 2)

On your friend's machine (Humble Ubuntu or ANY device):

1. **Open web browser** (Chrome, Firefox, etc.)

2. **Type in address bar:**
   ```
   http://172.28.45.12:8000
   ```
   (Replace with YOUR actual IP from Step 1)

3. **Press Enter**

**Your friend should see:**
- The same dashboard
- "CONNECTED" status
- Live camera feed from your Gazebo
- Working controls

4. **Your friend can control the robot!**
   - Click D-pad buttons
   - Use keyboard (W/A/S/D/Space)
   - Adjust speed slider
   - See real-time telemetry

---

## Troubleshooting

### Friend can't connect?

**Check network:**
```bash
# Your friend pings your IP
ping 172.28.45.12

# If ping fails:
# - Both must be on same WiFi network
# - Check Windows firewall (Step 2)
# - Try Windows host IP instead of WSL2 IP
```

**Get Windows host IP:**
```powershell
# On Windows (not WSL2)
ipconfig

# Look for "IPv4 Address" under your WiFi/Ethernet adapter
# Example: 192.168.1.100
# Friend tries: http://192.168.1.100:8000
```

### Camera feed not showing?

```bash
# Check if web_video_server is running
ros2 node list | grep web_video_server

# Check if camera topic exists
ros2 topic list | grep camera

# Check camera is publishing
ros2 topic hz /camera/image_raw
```

### "DISCONNECTED" status?

```bash
# Check if rosbridge is running
ros2 node list | grep rosbridge

# Check port 9090 is open
netstat -an | grep 9090
```

### Controls don't work?

```bash
# Check if /cmd_vel topic exists
ros2 topic list | grep cmd_vel

# Test manually
ros2 topic pub /cmd_vel geometry_msgs/Twist "{linear: {x: 0.5}}" --once
```

---

## Using Mobile Phone/Tablet

Your friend can also use a phone or tablet:

1. **Connect phone to same WiFi**
2. **Open browser on phone**
3. **Go to:** `http://172.28.45.12:8000`
4. **Control robot from phone!**

---

## Multiple Viewers

Multiple people can view simultaneously:
- Friend 1: `http://172.28.45.12:8000`
- Friend 2: `http://172.28.45.12:8000`
- Your phone: `http://172.28.45.12:8000`

All see the same feed and can control (last command wins).

---

## Stopping Everything

**To stop:**

1. **Terminal 2** (web dashboard): Press `Ctrl+C`
2. **Terminal 1** (robot): Press `Ctrl+C`

---

## Quick Reference

| Component | Port | URL |
|-----------|------|-----|
| Web Dashboard | 8000 | `http://<YOUR_IP>:8000` |
| WebSocket (rosbridge) | 9090 | Internal |
| Video Stream | 8080 | Internal |

**Your IP:** `172.28.45.12` (example - use your actual IP)

**Friend's URL:** `http://172.28.45.12:8000`

---

## Summary

**Device 1 (You - Jazzy):**
```bash
# Terminal 1
ros2 launch robot_bringup surveillance.launch.py

# Terminal 2
ros2 launch robot_bringup web_dashboard.launch.py
```

**Device 2 (Friend - Humble or ANY device):**
- Open browser
- Go to `http://<YOUR_IP>:8000`
- Done!

**No ROS2 version compatibility issues!** 🎉

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│  Device 1 (Your Machine - Jazzy WSL2)                       │
│                                                              │
│  ┌──────────────┐         ┌─────────────────────┐          │
│  │   Gazebo     │         │  Web Dashboard      │          │
│  │   Harmonic   │         │  Services           │          │
│  │              │         │                     │          │
│  │  • Robot     │◄────────┤  • rosbridge :9090  │          │
│  │  • Camera    │         │  • video_srv :8080  │          │
│  │  • LIDAR     │         │  • http_srv  :8000  │          │
│  │  • Nav2      │         │                     │          │
│  └──────────────┘         └─────────────────────┘          │
│         │                           │                       │
│         └───────────ROS2 Topics─────┘                       │
│                     /camera/image_raw                       │
│                     /cmd_vel                                │
│                     /odom                                   │
└─────────────────────────────┬───────────────────────────────┘
                              │
                              │ HTTP/WebSocket
                              │ (Ports 8000, 9090, 8080)
                              │
                    ┌─────────┴─────────┐
                    │   WiFi Network    │
                    └─────────┬─────────┘
                              │
┌─────────────────────────────┴───────────────────────────────┐
│  Device 2 (Friend's Machine - ANY OS)                       │
│                                                              │
│  ┌──────────────────────────────────────────────┐          │
│  │         Web Browser                          │          │
│  │         http://172.28.45.12:8000             │          │
│  │                                              │          │
│  │  ┌────────────────────────────────────┐    │          │
│  │  │  • Live Camera Feed                │    │          │
│  │  │  • Drive Controls (D-pad)          │    │          │
│  │  │  • Keyboard Controls (WASD)        │    │          │
│  │  │  • Speed Slider                    │    │          │
│  │  │  • Real-time Telemetry             │    │          │
│  │  └────────────────────────────────────┘    │          │
│  │                                              │          │
│  │  No ROS2 installation needed!                │          │
│  └──────────────────────────────────────────────┘          │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## Features

✅ **Cross-platform:** Works on Windows, Linux, Mac, Android, iOS
✅ **No ROS2 needed on viewer:** Just a web browser
✅ **Real-time video:** Live camera feed from Gazebo
✅ **Bidirectional control:** Control robot from any device
✅ **Multiple viewers:** Many people can watch/control simultaneously
✅ **Mobile friendly:** Works on phones and tablets
✅ **No version conflicts:** Jazzy/Humble compatibility not an issue

---

## Security Note

The web dashboard is accessible to anyone on your local network. For production use:
- Use HTTPS instead of HTTP
- Add authentication
- Use a VPN for remote access
- Restrict firewall rules to specific IPs

---

**Last Updated:** April 15, 2026
**Status:** Ready to use
