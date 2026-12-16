---
name: nus-access
description: Use before accessing authenticated NUS websites such as EduRec and NUS Microsoft 365 (Outlook), driving sign-in through Browser Use, agent Chrome, or Safari, or checking NUS VPN connectivity and sign-in failures.
---

# NUS access

Keep browser windows in the background. Never activate a browser, switch the user's tab, or relaunch an existing session to handle a sign-in prompt.

## Sign-in methods

The local TOTP generator is the default MFA method for automation. Keep the stored secret private (`~/Library/Application Support/nusvpn/totp.json`); never read or print it. Generate a fresh code only when the verification field is visible, put it directly into the field, and do not persist it in files, logs, or chat.

- `nusvpn code` prints a fresh 6-digit code valid for the current 30-second window. On CLI agents, run it through a shell tool; on tools without shell access, expose the command as a tool or ask the user.
- `nuslogin edurec` and `nuslogin microsoft` complete the browser flow in Chrome with the saved password and the local TOTP. They start their own Chrome on the target profile, so that profile must not be open in another browser. `--profile agent` (default) uses the Browser Use profile; `--profile vpn` uses the VPN Chrome profile. The agent profile directory is discovered from Chrome's `Local State`.
- `nusvpn` and `nusvpn full` connect the VPN with the saved password and local TOTP; `nusvpn code` is the fallback at a manual MFA prompt.
- Passkeys remain registered for normal Safari and Chrome and require the user's Touch ID. Do not prompt for a passkey when completing an automated sign-in.

## Browser sign-in

Reuse the requested browser's existing session. Browser Use, Safari, agent Chrome, and VPN Chrome have separate profiles and cookies; check the requested profile first. If the profile is busy, use its existing browser connection or report the conflict. Leave profile locks, cookies, and unrelated tabs alone.

Browser Use's persistent profile is `~/.local/share/browser-use/profiles/general` with Chrome's active profile directory. `nuslogin` cannot share a profile that is currently open; use the open browser session, or let `nuslogin` own the profile briefly when it is closed.

For EduRec:

1. Navigate to `https://myedurec.nus.edu.sg/cs90prd/?ncmd=alogin`.
2. Chrome autofills `#passwordInput`; click `#submitButton`.
3. Wait for `#verificationCodeInput`, fill it with `nusvpn code`, and click `#signInButton`.
4. Confirm `My Homepage` or the requested student page loaded.

For NUS Microsoft 365 (Outlook):

1. Before navigating, inject the passkey-suppression init script (`nusvpn.AUTH_SCRIPT`):

```js
(() => {
  try { Object.defineProperty(window, 'PublicKeyCredential', { get: () => undefined, configurable: true }); } catch (e) {}
  try { Object.defineProperty(Navigator.prototype, 'credentials', { get: () => undefined, configurable: true }); } catch (e) {}
})();
```

2. Navigate to `https://outlook.office.com/mail/`. Enter the NUS account email at `#i0116` if asked.
3. Click `#submitButton` with the autofilled password at `vafs.u.nus.edu`.
4. Fill the code at `#verificationCodeInput` (AD FS) or `#idTxtBx_SAOTCC_OTC` (Microsoft), then submit with `#signInButton` or `#idSubmit_SAOTCC_Continue`.
5. Answer "Stay signed in?" with `#idSIButton9` so the session survives restarts; confirm the school mailbox loaded.

If sign-in cannot complete (missing local secret, empty autofill, rejected code, unexpected passkey screen), report which step failed and leave manual verification to the user in the official browser UI. If a headless challenge cannot be handed over, explain that before switching modes because restarting can discard it. After verification, recheck the original destination.

## Session reuse

Confirm the requested destination loaded. For EduRec, look for My Homepage or the requested student page. For NUS Outlook, confirm the school mailbox loaded. A landing page, blank redirect, or filled form leaves access unconfirmed. Report session reuse separately from a fresh sign-in.

## VPN

Check the route to the requested NUS host and whether the service responds before changing the tunnel. On macOS, use the destination's route interface as evidence alongside reachability. A running launcher alone cannot establish connectivity. If the site responds with a sign-in page, handle website access separately.

Preserve a working connection. A fresh VPN login can displace the active session because NUS allows one session. If the tunnel is down, distinguish a routing failure from a sign-in challenge and report which check failed. Never reconnect solely to test authentication. Use `nusvpn logs` for recent diagnostics and `nusvpn off` to disconnect.

## Verify

- The requested destination is loaded in the requested browser.
- Session reuse and fresh sign-in are reported separately.
- Automated MFA used a fresh local code; no secret or code was exposed in logs or chat.
- No browser was activated, no user tab was switched, and no existing VPN session was displaced.
- If VPN was required, the destination route uses the expected tunnel interface and the host responds.
