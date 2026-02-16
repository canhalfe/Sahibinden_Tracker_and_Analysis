# =====================================================
# SAHIBINDEN.COM VEHICLE PRICE TRACKER
# Scraper Container (Chrome + undetected-chromedriver + noVNC + Flask API)
#
# Based on selenium/standalone-chrome which includes:
#   - Google Chrome browser
#   - Xvfb (virtual display)
#   - VNC server + noVNC (port 7900)
#
# We add on top:
#   - Python 3 + pip
#   - undetected-chromedriver (bypasses Cloudflare)
#   - Flask API (for n8n to trigger scraping)
# =====================================================

FROM selenium/standalone-chrome:latest

# Switch to root for installations
USER root

# Install Python 3 and pip
RUN apt-get update && apt-get install -y \
    python3-full \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.txt

# Copy project files
COPY scraper/ ./scraper/

# Create directories and set permissions for seluser
RUN mkdir -p /app/logs \
    && mkdir -p /app/chrome-profile \
    && mkdir -p /home/seluser/.local/share/undetected_chromedriver \
    && chown -R seluser:seluser /app \
    && chown -R seluser:seluser /home/seluser/.local

# Copy startup script
COPY docker/start.sh /app/start.sh
RUN chmod +x /app/start.sh

# Expose Flask API port (noVNC 7900 is already exposed by base image)
EXPOSE 5000

# Switch back to seluser (non-root, used by selenium image)
USER seluser

# Start both display services and Flask API
CMD ["/app/start.sh"]
