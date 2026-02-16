#!/bin/bash
# =====================================================
# Startup script for the scraper container
# Starts: Xvfb + VNC + noVNC (from selenium base image)
#         Flask API (our scraper)
# =====================================================

# --- Fix Chrome profile permissions (volume mount can override Dockerfile chown) ---
if [ -d "/app/chrome-profile" ]; then
    echo "[Startup] Fixing Chrome profile directory permissions..."
    # Remove stale lock files from previous crashes
    rm -f /app/chrome-profile/SingletonLock
    rm -f /app/chrome-profile/SingletonCookie
    rm -f /app/chrome-profile/SingletonSocket
fi

echo "[Startup] Starting display services (Xvfb, VNC, noVNC)..."
/opt/bin/entry_point.sh &

# Wait for virtual display to be ready
echo "[Startup] Waiting for display :99 to be ready..."
for i in $(seq 1 30); do
    if xdpyinfo -display :99 > /dev/null 2>&1; then
        echo "[Startup] Display :99 is ready."
        break
    fi
    sleep 1
done

# Start Flask API (scraper uses undetected-chromedriver with local Chrome)
echo "[Startup] Starting Scraper API on port 5000..."
cd /app
python3 -m scraper.api
