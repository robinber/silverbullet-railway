FROM ghcr.io/silverbulletmd/silverbullet:3.0.1-slim@sha256:111e1501cbe7b9c362b14c9ffb3ea1e8d5c32924dc9d46a127b4d790336c3ad0

RUN apk add --no-cache jq
COPY --chmod=755 start.sh /usr/local/bin/start-silverbullet
COPY seed/ /opt/silverbullet-seed/
ENV SB_FOLDER=/data SB_HOSTNAME=0.0.0.0 SB_PORT=3000 PUID=1000 PGID=1000
ENTRYPOINT ["/sbin/tini", "--", "/usr/local/bin/start-silverbullet"]
