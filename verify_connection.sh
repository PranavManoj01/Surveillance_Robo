#!/bin/bash
# =============================================================================
# verify_connection.sh — Run on Device 2 to verify connection to Device 1
# =============================================================================

set -e

echo "=========================================="
echo "  ROS2 Multi-Device Connection Checker"
echo "=========================================="
echo ""

# Check environment variables
echo "[1/5] Checking environment variables..."
if [ -z "$ROS_DOMAIN_ID" ]; then
    echo "  ❌ ROS_DOMAIN_ID not set. Run: source ~/device2_env.sh"
    exit 1
else
    echo "  ✓ ROS_DOMAIN_ID = $ROS_DOMAIN_ID"
fi

if [ -z "$FASTRTPS_DEFAULT_PROFILES_FILE" ]; then
    echo "  ❌ FASTRTPS_DEFAULT_PROFILES_FILE not set"
    exit 1
else
    echo "  ✓ FASTRTPS_DEFAULT_PROFILES_FILE = $FASTRTPS_DEFAULT_PROFILES_FILE"
fi

if [ ! -f "$FASTRTPS_DEFAULT_PROFILES_FILE" ]; then
    echo "  ❌ DDS XML file not found at $FASTRTPS_DEFAULT_PROFILES_FILE"
    exit 1
else
    echo "  ✓ DDS XML file exists"
fi

# Check DDS XML content
echo ""
echo "[2/5] Checking DDS XML configuration..."
DEVICE1_IP=$(grep -oP '(?<=<address>)[^<]+' "$FASTRTPS_DEFAULT_PROFILES_FILE" | head -1)
DEVICE2_IP=$(grep -oP '(?<=<address>)[^<]+' "$FASTRTPS_DEFAULT_PROFILES_FILE" | tail -1)

if [ "$DEVICE1_IP" == "DEVICE1_WSL_IP" ] || [ "$DEVICE2_IP" == "DEVICE2_IP" ]; then
    echo "  ❌ DDS XML still has placeholder IPs. Edit device2_setup.sh and run it again."
    exit 1
else
    echo "  ✓ Device 1 IP: $DEVICE1_IP"
    echo "  ✓ Device 2 IP: $DEVICE2_IP"
fi

# Test network connectivity
echo ""
echo "[3/5] Testing network connectivity to Device 1..."
if ping -c 2 -W 2 "$DEVICE1_IP" > /dev/null 2>&1; then
    echo "  ✓ Can ping Device 1 ($DEVICE1_IP)"
else
    echo "  ❌ Cannot ping Device 1 ($DEVICE1_IP)"
    echo "     Check network connection and firewall settings"
    exit 1
fi

# Check for ROS2 topics
echo ""
echo "[4/5] Checking for ROS2 topics from Device 1..."
echo "     (This may take 10-15 seconds for DDS discovery...)"

TOPICS=$(timeout 15 ros2 topic list 2>/dev/null || echo "")

if [ -z "$TOPICS" ]; then
    echo "  ❌ No topics found. Possible issues:"
    echo "     - Device 1 not running"
    echo "     - Firewall blocking DDS ports (7400-7900)"
    echo "     - Wrong IPs in DDS XML"
    echo "     - Different ROS_DOMAIN_ID on devices"
    exit 1
fi

# Check for specific surveillance robot topics
EXPECTED_TOPICS=("/camera/image_raw" "/odom" "/scan" "/cmd_vel")
MISSING_TOPICS=()

for topic in "${EXPECTED_TOPICS[@]}"; do
    if echo "$TOPICS" | grep -q "^$topic$"; then
        echo "  ✓ Found topic: $topic"
    else
        MISSING_TOPICS+=("$topic")
    fi
done

if [ ${#MISSING_TOPICS[@]} -gt 0 ]; then
    echo ""
    echo "  ⚠ Missing topics: ${MISSING_TOPICS[*]}"
    echo "     Device 1 may still be starting up. Wait 30s and try again."
else
    echo "  ✓ All expected topics found!"
fi

# Check topic rates
echo ""
echo "[5/5] Checking topic rates..."
echo "     Camera: "
timeout 5 ros2 topic hz /camera/image_raw 2>/dev/null | head -3 || echo "     (not publishing yet)"

echo ""
echo "=========================================="
echo "  ✓ Connection verification complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  - View camera: ros2 run rqt_image_view rqt_image_view"
echo "  - Full RViz:   ros2 launch robot_bringup viewer.launch.py"
echo "  - Control:     ros2 run teleop_twist_keyboard teleop_twist_keyboard"
echo ""
