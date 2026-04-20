#!/bin/bash
# =============================================================================
# device2_setup.sh — Run this ONCE on Device 2 (Viewer, native Linux, WSL, or
#                    any Ubuntu/Debian machine with ROS 2 Jazzy installed)
# =============================================================================
# 
# Before running:
#   Replace DEVICE1_WSL_IP and DEVICE2_IP below with actual IPs.
#   Device 1 WSL IP: run `hostname -I` inside Device 1's WSL terminal.
#   Device 2 IP:     run `hostname -I` or `ip addr` on Device 2.
#
# Minimum packages needed on Device 2:
#   sudo apt install ros-jazzy-desktop ros-jazzy-rmw-fastrtps-cpp \
#        ros-jazzy-teleop-twist-keyboard

set -e

DOMAIN_ID=42
DEVICE1_WSL_IP="REPLACE_WITH_DEVICE1_WSL_IP"   # e.g. 172.28.45.12
DEVICE2_IP="REPLACE_WITH_DEVICE2_IP"            # e.g. 192.168.1.105
DDS_XML="$HOME/fastdds_lan.xml"

# ── Write the FastDDS XML for Device 2 ───────────────────────────────────────
cat > "$DDS_XML" <<XMLEOF
<?xml version="1.0" encoding="UTF-8" ?>
<profiles xmlns="http://www.eprosima.com/XMLSchemas/fastRTPS_Profiles">
  <participant profile_name="default_xrce_dds_participant" is_default_profile="true">
    <rtps>
      <builtin>
        <discovery_config>
          <discoveryProtocol>SIMPLE</discoveryProtocol>
          <use_SIMPLE_EndpointDiscoveryProtocol>true</use_SIMPLE_EndpointDiscoveryProtocol>
          <use_MultilocationDiscoveryProtocol>false</use_MultilocationDiscoveryProtocol>
          <EDP>SIMPLE</EDP>
          <leaseDuration>
            <sec>DURATION_INFINITY</sec>
          </leaseDuration>
        </discovery_config>
        <metatrafficUnicastLocatorList>
          <locator><udpv4><port>0</port></udpv4></locator>
        </metatrafficUnicastLocatorList>
        <initialPeersList>
          <locator>
            <udpv4>
              <address>${DEVICE1_WSL_IP}</address>
              <port>7412</port>
            </udpv4>
          </locator>
          <locator>
            <udpv4>
              <address>${DEVICE2_IP}</address>
              <port>7412</port>
            </udpv4>
          </locator>
        </initialPeersList>
      </builtin>
      <sendBufferSize>4194304</sendBufferSize>
      <receiveBufferSize>4194304</receiveBufferSize>
    </rtps>
  </participant>
</profiles>
XMLEOF

echo "[Device 2] FastDDS XML written to $DDS_XML"

# ── Write sourceable env file ─────────────────────────────────────────────────
MY_IP=$(hostname -I | awk '{print $1}')

cat > "$HOME/device2_env.sh" <<EOF
#!/bin/bash
# Source this before any ros2 commands on Device 2
source /opt/ros/jazzy/setup.bash

export ROS_DOMAIN_ID=$DOMAIN_ID
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export FASTRTPS_DEFAULT_PROFILES_FILE=$DDS_XML
export ROS_IP=$DEVICE2_IP
export ROS_HOSTNAME=$DEVICE2_IP
export ROS_DISABLE_LOANED_MESSAGES=1

echo "[Device 2 ENV] Domain ID: \$ROS_DOMAIN_ID  IP: \$ROS_IP"
EOF

chmod +x "$HOME/device2_env.sh"
echo "[Device 2] Environment file written to: ~/device2_env.sh"
echo ""
echo "Next steps:"
echo "  1.  source ~/device2_env.sh"
echo "  2a. ros2 topic list          # verify you see Device 1 topics"
echo "  2b. ros2 run rqt_image_view rqt_image_view   # camera feed"
echo "  2c. ros2 launch robot_bringup viewer.launch.py  # full RViz view"
