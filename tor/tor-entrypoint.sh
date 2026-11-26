#!/bin/bash
set -Eeuo pipefail

# Sync system clock to prevent Tor clock-skew issues (common with Docker Desktop on macOS)
ntpdate -s pool.ntp.org || echo "Warning: NTP sync failed, continuing with current clock"

# Create config file if it doesn't exist
if [ ! -f "/etc/tor/torrc" ]; then
    /usr/local/bin/create-conf.sh
fi

exec "$@"