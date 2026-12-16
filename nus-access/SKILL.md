---
name: nus-access
description: Use before accessing authenticated NUS websites in Browser Use or Safari, including EduRec and NUS Microsoft 365 (Outlook), or checking NUS VPN connectivity and sign-in failures.
---

# NUS access

Keep browser windows in the background. Never activate a browser, switch the user's tab, or relaunch it to handle a sign-in prompt.

## Websites

Reuse the requested browser's existing session. For Browser Use, check the active persistent profile first. Safari, agent Chrome, and VPN Chrome can have different sessions. If the profile is busy, use its existing browser connection or report the conflict. Leave profile locks, cookies, and unrelated tabs alone.

Confirm the requested destination loaded. For EduRec, look for My Homepage or the requested student page. For NUS Outlook, confirm the school mailbox loaded. A landing page, blank redirect, or filled form leaves access unconfirmed. Report session reuse separately from a fresh sign-in.

At a sign-in or MFA challenge, leave verification to the user in the official browser UI. Keep passwords, authenticator secrets, and codes out of agent tools, screenshots, and logs. If a headless challenge cannot be handed over, explain that before switching modes because restarting can discard it. After verification, recheck the original destination.

## VPN

Check the route to the requested NUS host and whether the service responds before changing the tunnel. On macOS, use the destination's route interface as evidence alongside reachability. A running launcher alone cannot establish connectivity. If the site responds with a sign-in page, handle website access separately.

Preserve a working connection. A fresh VPN login can displace the active session. If the tunnel is down, distinguish a routing failure from a sign-in challenge and report which check failed. Never reconnect solely to test authentication.
