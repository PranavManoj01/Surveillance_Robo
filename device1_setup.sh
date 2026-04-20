#!/bin/bash
# =============================================================================
# device1_setup.sh — Run this ONCE on Device 1 (WSL2, Controller)
# =============================================================================
# This script:
#   1. Finds the WSL2 IP and Windows host IP
#   2. Fills in the DDS XML config with real IPs
#   3. Adds the firewall rule on Windows (run from PowerShell as admin separately)
#   4. Prints the full env block you must source before launching

set -e

DOMAIN_ID=42
WORKSPACE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DDS_XML="$HOME/fastdds_lan.xml"

# ── Detect WSL2 IP ───────────────────────────────────────────────────────────
WSL_IP=$(hostname -I | awk '{print $1}')
echo "[Device 1] WSL2 IP detected: $WSL_IP"

# ── Copy and patch DDS XML ────────────────────────────────────────────────────
# Use the XML from the workspace
SRC_XML="$WORKSPACE/src/robot_bringup/config/dds_fastrtps.xml"
if [ ! -f "$SRC_XML" ]; then
  echo "[ERROR] Could not find dds_fastrtps.xml at $SRC_XML"
  exit 1
fi

cp "$SRC_XML" "$DDS_XML"
# Replace placeholder with actual WSL IP
sed -i "s/DEVICE1_WSL_IP/$WSL_IP/g" "$DDS_XML"

echo "[Device 1] DDS XML written to: $DDS_XML"
echo ""
echo "============================================================"
echo "  IMPORTANT: Tell Device 2 the following IPs:"
echo "    WSL2 IP  (for DDS_XML peer list): $WSL_IP"
echo "    Windows Host IP (check via 'ipconfig' on Windows):"
WIN_HOST=$(cat /etc/resolv.conf | grep nameserver | awk '{print $2}')
echo "      Likely Windows host: $WIN_HOST"
echo "============================================================"
echo ""
echo "Next: source the environment, then launch:"
echo ""
echo "  source ~/device1_env.sh"
echo "  ros2 launch robot_bringup surveillance.launch.py"
echo ""

# ── Write sourceable env file ─────────────────────────────────────────────────
cat > "$HOME/device1_env.sh" <<EOF
#!/bin/bash
# Source this before any ros2 commands on Device 1
source /opt/ros/jazzy/setup.bash
source $WORKSPACE/install/setup.bash

export ROS_DOMAIN_ID=$DOMAIN_ID
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export FASTRTPS_DEFAULT_PROFILES_FILE=$DDS_XML

# Tell FastDDS which WSL network interface to use
export ROS_IP=$WSL_IP
export ROS_HOSTNAME=$WSL_IP

# Fix image transport — use raw (not compressed) unless bandwidth is a problem
export ROS_DISABLE_LOANED_MESSAGES=1

echo "[Device 1 ENV] Domain ID: \$ROS_DOMAIN_ID  IP: \$ROS_IP"
EOF

chmod +x "$HOME/device1_env.sh"
echo "[Device 1] Environment file written to: ~/device1_env.sh"
echo "Run: source ~/device1_env.sh"
