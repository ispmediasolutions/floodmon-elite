# Architecture

## Detection pipeline
1. Read a configured web-server log stream.
2. Parse only events matching an explicitly configured set of suspicious request patterns.
3. Extract and validate the client IPv4 address using the correct log field, accounting for trusted reverse proxies.
4. Ignore addresses in the trusted whitelist.
5. Count observations within a rolling time window.
6. Emit a structured event for dashboard visibility.
7. When a configured threshold is reached, add the address to a dedicated ipset and record the action.

## Critical design constraints
- A raw IP regex against an entire log line is not sufficient to identify the true client address or malicious intent.
- Do not count every `.ts` segment request as a hostile event.
- Account for NAT, shared public IPs, proxies and CDN layers.
- Classify detections separately (for example, probe scan vs authentication abuse).
- Keep streaming/restream and SSH security policies separate.
- Provide automatic expiry or a documented manual review/unblock process.

## Dashboard
The planned Flask dashboard will expose read-only status and event data plus authenticated, CSRF-protected actions for whitelist and block-list administration. It must not run an unauthenticated privileged API on a public interface.
