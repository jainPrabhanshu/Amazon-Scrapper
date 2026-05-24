#!/usr/bin/env bash

# Number of instances
INSTANCES=50

# Base ports
BASE_SOCKS_PORT=9050
BASE_CONTROL_PORT=9051
BASE_HTTP_PORT=9080
BASE_PRIVOXY_PORT=8180

# Create working directory
mkdir -p tor_privoxy_multi

for i in $(seq 1 $INSTANCES); do
    SOCKS_PORT=$((BASE_SOCKS_PORT + (i - 1) * 10))
    CONTROL_PORT=$((BASE_CONTROL_PORT + (i - 1) * 10))
    HTTP_PORT=$((BASE_HTTP_PORT + (i - 1)))
    PRIVOXY_PORT=$((BASE_PRIVOXY_PORT + (i - 1)))

    TOR_DATA_DIR="tor_privoxy_multi/tor_data_$i"
    PRIVOXY_DIR="tor_privoxy_multi/privoxy_$i"

    mkdir -p "$TOR_DATA_DIR"
    mkdir -p "$PRIVOXY_DIR"

    # ---------- Tor Configuration ----------
    TORRC_FILE="tor_privoxy_multi/torrc_$i"

    cat > "$TORRC_FILE" <<EOF
SocksPort 127.0.0.1:$SOCKS_PORT
ControlPort 127.0.0.1:$CONTROL_PORT
DataDirectory $PWD/$TOR_DATA_DIR
Log notice stdout
EOF

    # Start Tor instance
    tor -f "$TORRC_FILE" > "tor_privoxy_multi/tor_$i.log" 2>&1 &
    echo "Started Tor instance $i: SOCKS at $SOCKS_PORT, Control at $CONTROL_PORT"

    # ---------- Privoxy Configuration ----------
    PRIVOXY_CONF="$PRIVOXY_DIR/config"

    cat > "$PRIVOXY_CONF" <<EOF
listen-address  127.0.0.1:$PRIVOXY_PORT
toggle  1
enable-remote-toggle  0
enable-remote-http-toggle  0
enable-edit-actions 0
enforce-blocks  0
forward-socks5t   /   127.0.0.1:$SOCKS_PORT .
accept-intercepted-requests 1
allow-cgi-request-crunching 1
buffer-limit 4096
EOF

    # Start Privoxy instance
    privoxy "$PRIVOXY_CONF" > "tor_privoxy_multi/privoxy_$i.log" 2>&1 &
    echo "Started Privoxy instance $i: HTTP at $PRIVOXY_PORT tunneling to SOCKS $SOCKS_PORT"
done
