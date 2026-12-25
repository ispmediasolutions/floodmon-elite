# Dashboard

The prototype used Flask with a server-rendered HTML page and a dark green UI. The public version will be rebuilt with service status, current ipset members, safe unblock operation, whitelist add/remove, recent structured events and live event counters.

The earlier prototype had state-changing GET routes and no demonstrated authentication; it must not be deployed as a production-facing service without authentication, CSRF protection, authorization and audit logging.
