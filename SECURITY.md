# Security Policy

## Scope & Safety Boundary

`unitree-cyclonedds-doctor` is a strictly offline/host-local network configuration and socket diagnostic utility:

- UDP socket probes target loopback (`127.0.0.1`) and host-local multicast (`TTL=0`) only — zero RTPS or motor frames are ever transmitted onto external robot subnets.
- No credentials, API keys, or proprietary robot control firmware are bundled.

## Reporting a Vulnerability

Please email `opensource@lllrobots.com` with reproduction details and affected version (`v1.0.0`).
