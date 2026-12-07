# Installation and live integration checklist

Run these commands from the repository root on Windows with Python 3.12 or newer:

```powershell
./scripts/setup.ps1
./scripts/start.ps1
```

Open http://127.0.0.1:8080. Setup installs dependencies, creates `.env` only if it is missing, and runs the tests. It never overwrites existing credentials. If PowerShell blocks scripts, run the equivalent commands in README.md rather than changing the computer's security policy.

## Geolocation

No account key is required for the initial ipapi.co lookup attempt. Access still depends on the provider's current limits. Enter `8.8.8.8`, then `2606:4700:4700::1111`. A returned result proves that lookup only. Account restrictions and missing coordinates must be reported, not replaced with invented live data. Optional account key: `IPAPI_KEY` in `.env`.

## Cisco DevNet NETCONF

1. Open https://developer.cisco.com/sandbox and sign in with your own Cisco account. Select the IOS XE sandbox available to your account. Follow its reservation/VPN instructions if required.
2. Copy the **current** hostname, NETCONF port, username and password into `.env`. Do not use credentials copied from an old tutorial. Record the displayed model and software release in your report only after checking them.
3. Obtain the SSH host fingerprint from a trusted sandbox source. Enroll the matching host key in the current user's SSH `known_hosts`. For a nonstandard port, the entry must identify `[hostname]:port`. Never accept an unverified `ssh-keyscan` output or disable host-key verification.
4. Restart GeoNet and select **Retrieve interfaces**. The device must advertise `ietf-interfaces`. GeoNet sends NETCONF `get` only. An unsupported model or failed authentication is a real failure, not a successful demo.
5. Capture the interface table and time of retrieval. Do not show passwords, tokens or private account pages in the recording.

## Webex

1. Sign in at https://developer.webex.com/docs/getting-started with your Webex account. A personal token is short-lived; for repeated demonstrations, use an authorized bot added to a dedicated project space or a suitable OAuth integration.
2. Set `WEBEX_ACCESS_TOKEN` and `WEBEX_ROOM_ID` in `.env`. The token identity must have access to that space. Do not commit `.env`.
3. Restart GeoNet, complete a live lookup, and select **Send summary to Webex** when you intend to send it to the configured space.
4. Verify the actual message in Webex. A timeout does not prove no message was sent; check before retrying. No CI test sends messages.

## Jenkins

Use the separate [Jenkins guide](JENKINS.md). GitHub Actions and Jenkins are different systems. A green Actions run does not prove a Jenkins build occurred.

## Evidence still needed for a complete live demonstration

| Evidence | Record after successful verification |
|---|---|
| Live IPv4 and IPv6 lookup | |
| Cisco device model / IOS XE release | |
| Authorized NETCONF retrieval | |
| User-triggered Webex message | |
| Jenkins job URL and successful build number | |
| Team Scrum roles, sprint records and code reviews | |

The `/health` route confirms the local process only. `/api/status` reports configuration flags, never credentials and never an assertion that external connections have passed.
