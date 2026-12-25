# FLOODMON ELITE

**Linux anti-flood monitoring and firewall management for ISP infrastructure.**

FLOODMON ELITE is an ISP-focused security project intended to monitor web-server logs, identify suspicious request patterns, and manage IPv4 blocks through Linux `ipset` and `iptables`. It also includes a Flask-based web dashboard for operational visibility and whitelist administration.

> **Project status: initial public scaffold.** The repository is being prepared from the previous prototype. Components must be reviewed and tested against the target server before production use.

## Planned components
- Bash log monitor with configurable thresholds and time windows.
- IPv4 block management using `ipset` and an explicit firewall rule.
- Whitelist management for trusted customers, distributors, panel and restream sources.
- Flask dashboard for service status, block list, whitelist and recent events.
- Live attack/event view with IP, observed hits, timestamp and classification.
- Installation and systemd service templates.
- Operational documentation and validation tests.

## Important safety requirements
- A high request rate alone does not prove malicious activity. IPTV clients can make frequent legitimate segment requests and reconnect.
- Protect legitimate restream traffic. SSH and streaming security scopes must remain separate.
- Validate every IP address before writing firewall state.
- Test in a lab or maintenance window before enabling automatic blocking on production servers.
- Do not expose the dashboard publicly without authentication, HTTPS and network access controls.
- A running monitor process does not by itself prove packets are being blocked.
- Do not commit customer IP inventories, live logs, credentials, API keys, tokens, or production configuration.

## Repository layout
```text
floodmon-elite/
├── core/                 # Detection engine
├── dashboard/            # Flask API and web UI
├── config/               # Safe example configuration
├── services/             # systemd unit templates
├── docs/                 # Installation and operations guides
├── tests/                # Validation tests
├── installer/            # Installation helpers
├── requirements.txt
├── .gitignore
└── README.md
```

## Initial setup
See [docs/INSTALLATION.md](docs/INSTALLATION.md). The initial public scaffold does not yet contain a production-ready installer or verified engine release.

## License
MIT. See [LICENSE](LICENSE).
