# systemd service templates

Service unit files will be added after engine paths, execution user, log locations, and startup dependencies are finalized.

The service should start after the relevant filesystem/network and firewall prerequisites, restart on unexpected failures, and use explicit permissions. Do not copy a unit into production until its paths and dependencies are checked on the target host.
