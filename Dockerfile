FROM python:3.13-slim
RUN apt-get update \
  && apt-get install -y --no-install-recommends ca-certificates curl git imagemagick make poppler-utils unzip \
  && rm -rf /var/lib/apt/lists/*
ARG RCLONE=v1.76.1
RUN cd /tmp \
  && curl -sSfLO "https://github.com/rclone/rclone/releases/download/$RCLONE/rclone-$RCLONE-linux-amd64.zip" \
  && curl -sSfL "https://github.com/rclone/rclone/releases/download/$RCLONE/SHA256SUMS" | grep "rclone-$RCLONE-linux-amd64.zip" | sha256sum -c - \
  && unzip -q "rclone-$RCLONE-linux-amd64.zip" && mv "rclone-$RCLONE-linux-amd64/rclone" /usr/local/bin/ \
  && rm -rf /tmp/rclone-*
COPY --from=ghcr.io/astral-sh/uv:0.8.15 /uv /usr/local/bin/uv
ENV ELAN_HOME=/opt/elan PATH=/opt/elan/bin:$PATH UV_LINK_MODE=copy
RUN curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh \
  | sh -s -- -y --no-modify-path --default-toolchain leanprover/lean4:v4.23.0
WORKDIR /app
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
RUN uv sync --frozen --no-dev
COPY lakefile.toml lake-manifest.json lean-toolchain LawKit.lean ./
COPY LawKit/Basic.lean ./LawKit/
COPY tools ./tools
COPY cloud/job.sh ./cloud/
RUN chmod +x tools/*.sh cloud/job.sh
ENTRYPOINT ["sh", "cloud/job.sh"]
