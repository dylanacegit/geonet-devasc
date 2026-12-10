# Installation and live integration checklist

Run these commands from the repository root on Windows with Python 3.12 or newer:

```powershell
./scripts/setup.ps1
./scripts/start.ps1
```

Open http://127.0.0.1:8080. Setup installs dependencies, creates `.env` only if it is missing, and runs the tests. It never overwrites existing credentials. If PowerShell blocks scripts, run the equivalent commands in README.md rather than changing the computer's security policy.

## Offline dependency installation on Windows

For 64-bit Windows with Python 3.14, the **Windows offline dependencies** GitHub Actions workflow builds wheels from the package registry, installs them in a fresh offline virtual environment, runs the Python tests, and uploads `geonet-windows-python314`. Download that artifact from a successful run in this private repository while signed in to GitHub. Artifacts expire after seven days; rerun the workflow when needed. Obtain the archive only from this project's Actions run.

Extract the archive into `.local/offline-deps`, so that `manifest.json`, `requirements-dev.txt`, and `wheels/` are directly inside that directory. Then run:

```powershell
python -m venv .venv
./.venv/Scripts/python.exe scripts/install_offline.py .local/offline-deps
if (-not (Test-Path -LiteralPath '.env')) { Copy-Item -LiteralPath '.env.example' -Destination '.env' }
./.venv/Scripts/python.exe -m unittest discover -s tests -v
./scripts/start.ps1 -Demo
```

The installer checks the platform, virtual environment, manifest hashes, and wheel list, then calls pip with `--no-index`. Checksums detect damaged or altered files relative to the manifest; they are not an independent signature of its publisher. Keep the printed source commit with the verification evidence. The bundle supplies Python dependencies only; it does not install Python, Java, Jenkins, or live integration credentials. Demo mode uses labeled fixtures. Start without `-Demo` for live integrations.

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

## Live demonstration evidence

| Evidence | Record after successful verification |
|---|---|
| Live IPv4 and IPv6 lookup | Verified December 10, 2026; see [live verification](LIVE-VERIFICATION-2026-12-10.md). |
| Cisco device model / IOS XE release | |
| Authorized NETCONF retrieval | |
| User-triggered Webex message | Verified December 10, 2026, 12:30 PM Philippine time in GeoNet Project Demo. |
| Jenkins job URL and successful build number | |
| Team Scrum roles, sprint records and code reviews | |

The `/health` route confirms the local process only. `/api/status` reports configuration flags, never credentials and never an assertion that external connections have passed.
