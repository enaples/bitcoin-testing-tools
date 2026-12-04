ARG OS=ubuntu
ARG OS_VER=noble
FROM ${OS}:${OS_VER} AS electrum-server
ARG DEBIAN_FRONTEND=noninteractive

# Set TimeZone
ENV TIMEZONE=Europe/Rome
RUN ln -snf /usr/share/zoneinfo/$TIMEZONE /etc/localtime && echo $TIMEZONE > /etc/timezone

# Install dependencies
RUN apt-get update -qq && apt-get install -qq -y \
    nano curl jq openssl git openssh-client build-essential clang libclang-dev cmake

# Install Rust via rustup (apt's cargo is too old to parse recent Cargo.lock files)
ARG RUST_VER=1.95
ENV PATH="/root/.cargo/bin:$PATH"
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | \
    sh -s -- -y --default-toolchain ${RUST_VER} --profile minimal

# 0.9.x can't parse Bitcoin Core 28's list-typed `warnings` RPC field;
# 0.12+ requires Bitcoin Core 31+, so stay on 0.11.x until bitcoind is upgraded.
ARG ELECTRS_VERSION="0.11.1"
# Roman Zeyde's SSH signing key: releases since 0.11.1 are SSH-signed (up to
# 0.11.0 they were PGP-signed). Pinned rather than fetched at build time; it is
# the signing key on github.com/romanz (api.github.com/users/romanz/ssh_signing_keys),
# fingerprint SHA256:GifMn7F2swVKyn6MewbQHrYCs4i/bPK7gnwxhuPz/YA.
ARG ELECTRS_SIGNER_PUBKEY="ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAZVq/3fgkildjN/MqEnhrP5550sDpFzGxMwevr5q/9w"
ENV BTC_HOST="btc_sig_miner"
ENV BTC_P2P_PORT=38333
ENV BTC_RPC_PORT=38332
RUN mkdir -p /electrum

RUN cd /electrum && \
    git clone --depth=1 --branch v${ELECTRS_VERSION} https://github.com/romanz/electrs.git

# Verify the release tag's SSH signature against the pinned key
RUN cd /electrum/electrs && \
    echo "me@romanzey.de ${ELECTRS_SIGNER_PUBKEY}" > /tmp/allowed_signers && \
    git -c gpg.ssh.allowedSignersFile=/tmp/allowed_signers verify-tag v${ELECTRS_VERSION} && \
    rm /tmp/allowed_signers

# Build electrs
RUN cd /electrum/electrs && \
    cargo build --locked --release && \
    install -m 0755 -o root -g root -t /usr/local/bin /electrum/electrs/target/release/electrs

COPY electrs-entrypoint.sh /usr/local/bin
COPY create-conf.sh /usr/local/bin
COPY wait-for-bitcoind.sh /usr/local/bin
RUN chmod +x /usr/local/bin/electrs-entrypoint.sh
RUN chmod +x /usr/local/bin/create-conf.sh
RUN chmod +x /usr/local/bin/wait-for-bitcoind.sh

EXPOSE 60601
ENTRYPOINT ["/usr/local/bin/electrs-entrypoint.sh"]

WORKDIR /root/electrs
CMD ["electrs", "--conf", "/electrum/electrs.conf"]
