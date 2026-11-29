FROM ghcr.io/silverbulletmd/silverbullet:3.0.1@sha256:c6604f0daef79a842bbee366abb843f88723c4b0504549078da56778a9d854b4

RUN apk add --no-cache jq
COPY --chmod=755 start.sh /usr/local/bin/start-silverbullet
COPY seed/ /opt/silverbullet-seed/
ENV SB_FOLDER=/data SB_HOSTNAME=0.0.0.0 SB_PORT=3000 PUID=1000 PGID=1000
ENTRYPOINT ["/sbin/tini", "--", "/usr/local/bin/start-silverbullet"]
