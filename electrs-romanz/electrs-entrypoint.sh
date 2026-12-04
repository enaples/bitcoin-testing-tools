#!/bin/bash
set -Eeuo pipefail

/usr/local/bin/wait-for-bitcoind.sh
/usr/local/bin/create-conf.sh

# create-conf.sh rewrites electrs.conf on every start, so the magic is always appended.
# electrs >= 0.11.1 calls it `magic` and silently ignores the old `signet_magic`,
# falling back to the public signet's magic (0a03cf40).
SIG_MAGIC=$(cat /bitcoind/sig_magic.txt)
echo "magic = \"${SIG_MAGIC}\"" >> "/electrum/electrs.conf"
cat "/electrum/electrs.conf"

exec "$@"
