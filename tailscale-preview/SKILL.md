---
name: tailscale-preview
description: Expose local previews, review pages, or dashboards via a direct Tailscale IPv4 and port link instead of localhost. Use whenever sharing a link to a service running on the local machine.
---

# Tailscale Preview Links

Never send `localhost` links for local previews, review pages, or dashboards. Always expose a direct Tailscale IPv4 and port link (prefer IP over MagicDNS because iOS has failed to resolve MagicDNS hostnames).

## Steps

1. Discover the machine's IPv4 with `tailscale ip -4`.
2. Check `tailscale serve status` and reuse a suitable existing mapping while preserving unrelated mappings.
3. Publish through tailnet-only TCP forwarding so requests to the IP do not depend on hostname routing:

```sh
tailscale serve --bg --tcp=<external-port> tcp://127.0.0.1:<local-port>
```

4. Open and verify the exact `http://<tailscale-ip>:<port>/<path>` link before sending it.
5. Keep the service tailnet-only. Never enable public Funnel access without explicit authorization.

## HTTPS Caveat

HTTP is not a browser secure context, even over Tailscale. Flag clipboard or other secure-context limitations. If the feature requires HTTPS, set up or retain an HTTPS endpoint and verify access instead of claiming the HTTP link supports it.
