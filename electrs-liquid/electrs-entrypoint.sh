#!/bin/bash
set -Eeuo pipefail

source /usr/local/bin/wait-for-elementsd.sh

# The initial issuance prevtx (the txid spent by the genesis block's issuance tx)
# changes every time the federation is recreated: read it from the node unless given.
if [ -z "${CUSTOM_LIQUID_ISSUANCE_PREVOUT}" ]; then
    rpc() {
        curl --silent --user "$ELM_USER:$ELM_PASS" -H 'content-type: text/plain;' \
            --data-binary "{\"jsonrpc\": \"1.0\", \"id\": \"electrs-liquid\", \"method\": \"$1\", \"params\": $2}" \
            "http://$ELM_HOST:$ELM_PORT/"
    }
    genesis=$(rpc getblockhash '[0]' | jq -r '.result')
    CUSTOM_LIQUID_ISSUANCE_PREVOUT=$(rpc getblock "[\"$genesis\", 2]" | jq -r '.result.tx[1].vin[0].txid // empty')
    if [ -z "$CUSTOM_LIQUID_ISSUANCE_PREVOUT" ]; then
        echo "Could not read the initial issuance prevtx from $ELM_HOST:$ELM_PORT" >&2
        exit 1
    fi
    export CUSTOM_LIQUID_ISSUANCE_PREVOUT
fi
echo "Initial issuance prevtx: $CUSTOM_LIQUID_ISSUANCE_PREVOUT"

# CMD is passed in exec form, so Docker does not expand the ${VARS} in it.
# Expand each argument here (envsubst-style) before exec'ing electrs.
args=()
for arg in "$@"; do
    args+=("$(eval echo "$arg")")
done

exec "${args[@]}"
