# Installation and safe deployment

This guide describes preparation only. The first public scaffold is not a tested production release.

## 1. Inspect your environment
Confirm the Linux distribution and version, active firewall backend, log path, and service manager:

```bash
cat /etc/os-release
command -v ipset
command -v iptables
systemctl --version
```

Do not install packages or alter firewall rules on a busy IPTV server without a maintenance plan.

## 2. Confirm the actual web-server log
Identify the correct access/error log for your Xtream/Nginx deployment. The engine must parse the actual format. Do not point it blindly at an unrelated log: broad IPv4 extraction can count legitimate traffic and cause false positives.

## 3. Prepare the whitelist
Use one IPv4 address per line. Validate addresses and keep the file outside the public repository. Include only trusted customer/distributor/panel IPs whose ownership has been confirmed.

## 4. Firewall integration
The engine is intended to add blocked IPv4 addresses to a dedicated ipset and use a clearly documented INPUT-chain DROP rule. Before enabling that rule, inspect existing rules and chain ordering, confirm legitimate management and streaming traffic will not be interrupted, verify ipset persistence across reboot, and have console/provider access and a rollback plan.

## 5. Dashboard exposure
Run the Flask app on localhost by default. For remote administration, use a reverse proxy with HTTPS and authentication, restrict source IPs or use a VPN, and implement CSRF protection and audit logging. Do not expose a debug Flask server or unauthenticated state-changing endpoints to the Internet.

## 6. Production readiness checklist
- [ ] Unit tests pass.
- [ ] Log parser tested against representative redacted logs.
- [ ] Whitelist validation and duplicate handling tested.
- [ ] Thresholds tuned against normal IPTV playback and restream traffic.
- [ ] Firewall rule order reviewed and rollback tested.
- [ ] Dashboard authentication, HTTPS, CSRF protection and access restrictions enabled.
- [ ] systemd dependency ordering and restart behavior tested.
- [ ] Reboot persistence verified in a lab.
- [ ] False-positive monitoring completed before production rollout.
