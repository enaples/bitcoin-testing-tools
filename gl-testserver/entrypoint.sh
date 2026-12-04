#!/bin/sh
set -e

# The scheduler keeps its nodes in memory, so every start is a fresh server:
# remove the last run's certificates and metadata (./data is a bind mount).
rm -rf /data/gl-testserver /data/metadata.json /data/.env

if [ -n "$GL_LSP_NODE_ID_FILE" ]; then
    echo "Waiting for the LSP node id in $GL_LSP_NODE_ID_FILE"
    tries=0
    until [ -s "$GL_LSP_NODE_ID_FILE" ]; do
        tries=$((tries + 1))
        if [ "$tries" -ge 120 ]; then
            echo "LSP node id not found after 10 minutes, starting without it"
            break
        fi
        sleep 5
    done
    if [ -s "$GL_LSP_NODE_ID_FILE" ]; then
        lsp="$(cat "$GL_LSP_NODE_ID_FILE")@$GL_LSP_ADDR"
        export GL_PEERS="${GL_PEERS:+$GL_PEERS,}$lsp"
    fi
fi

echo "Peers: ${GL_PEERS:-none}"
exec gltestserver run --directory /data "$@"