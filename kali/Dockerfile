# Local Kali desktop: same KasmWeb image plus basic network tools and passwordless sudo
FROM kasmweb/kali-rolling-desktop:1.16.0
USER root
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      sudo iputils-ping dnsutils net-tools iproute2 traceroute netcat-openbsd \
 && rm -rf /var/lib/apt/lists/* \
 && echo 'kasm-user ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/kasm-user \
 && chmod 0440 /etc/sudoers.d/kasm-user \
 && echo 'precedence ::ffff:0:0/96  100' >> /etc/gai.conf
USER 1000
