# GeoNet

A Python dashboard for public-IP geolocation, a geographic map, read-only Cisco IOS XE interface retrieval, and user-requested Webex summaries.

IT26210 (DEVASC) academic project. This repository contains implementation code and automated tests. Live service validation and a running Jenkins job are separate setup milestones; their presence must not be inferred from the code alone.

## Selected stack

| Area | Selection |
| --- | --- |
| Language and dashboard | Python 3.12+, Flask, HTML/CSS/JavaScript |
| Geolocation | ipapi.co HTTPS JSON API |
| Map | Leaflet 1.9.4 and OpenStreetMap tiles |
| Device integration | ncclient, NETCONF over SSH, ietf-interfaces YANG model |
| Target lab | Cisco DevNet Catalyst 8000V / IOS XE sandbox |
| Notifications | Webex Messaging API; one configured team space |
| Local serving | Waitress bound to 127.0.0.1:8080 |
| Version control | GitHub: https://github.com/dylanacegit/geonet-devasc |
| Automated verification | Python unittest; Jenkinsfile; supplemental GitHub Actions |

The exact IOS XE release is supplied by the selected sandbox and must be recorded from that active device. No installed version is assumed or fabricated.

## Run on Windows

Install Python 3.12 or later and Git. From PowerShell:

```powershell
git clone https://github.com/dylanacegit/geonet-devasc.git
cd geonet-devasc
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe run.py
```

Open http://127.0.0.1:8080. Activating the virtual environment is optional when using the explicit Python path above. No PowerShell execution-policy change is needed.

The application never starts a server during unit tests. It binds to localhost and does not enable debug mode. A secret session key is generated on each process start, so restarting clears existing browser sessions.

## Configure external integrations

Edit the ignored `.env` file locally. Do not paste passwords or tokens into documentation, screenshots, commits, or pull requests.

### ipapi.co

The application requests `https://ipapi.co/{ip}/json/`. Set `IPAPI_KEY` only when your account requires one. The response is bounded, the requested address is checked against the returned address, and absent coordinates are displayed as unavailable. This project does not guarantee a free quota or service availability.

### Cisco DevNet NETCONF

1. Open https://developer.cisco.com/sandbox and select the Catalyst 8000V / IOS XE environment available to your account.
2. Use its current host, NETCONF port, and authorized credentials in `.env`. Complete any reservation or VPN prerequisites shown for that environment.
3. Verify the server SSH host-key fingerprint through the sandbox administrator or a trusted source, then enroll that key in the account's standard SSH `known_hosts` file. For a nonstandard port, the entry uses `[hostname]:port`. Do not blindly trust a scanned key or disable host-key verification.
4. Restart GeoNet and select **Retrieve interfaces**. The application checks advertised `ietf-interfaces` support and uses a read-only NETCONF `get` request.
5. Record the actual model, `show version` output obtained through an authorized session, supported module revision, and test date in the project evidence. The dashboard does not claim to discover the device software version.

The request covers `interfaces` and the legacy `interfaces-state` container. Available state fields depend on the server's model revision and capabilities. Absent fields remain unavailable. No `edit-config`, commit, or configuration-writing operation is used.

### Webex

Set `WEBEX_ACCESS_TOKEN` and `WEBEX_ROOM_ID`. The authenticated bot or user must have permission to post in that space. Perform a successful lookup, then select **Send summary to Webex**. The application sends the last successful result from its signed session rather than accepting arbitrary message text or destination IDs from the browser.

Do not retry a timed-out notification before checking the space; the service might have accepted it before the connection timed out. Tests and CI never send live Webex messages.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`test_services.py` can also run using the standard Python library alone. It verifies address validation, missing and mismatched provider data, notification behavior, XML parsing, model checks, and read-only connection behavior using mocked transports. `test_web.py` requires Flask and python-dotenv and covers HTTP routes, request validation, host restrictions, signed-session behavior, and unconfigured integrations.

A skipped route suite is not full verification. Install all dependencies before assessing the complete application. See `docs/VALIDATION.md` for the actual verification status of this initial delivery.

## Jenkins setup

1. Use a Jenkins agent with Python 3.12+ and Git. Install the Pipeline, Git, and JUnit plugins.
2. Add repository checkout credentials in Jenkins Credentials for this private repository. Never embed a token in the repository URL or Jenkinsfile.
3. Create a **Pipeline** job and choose **Pipeline script from SCM > Git**. Set this repository's clone URL, credentials, the branch to test, and script path `Jenkinsfile`.
4. Run **Build Now** once. The Jenkinsfile sets SCM polling approximately every five minutes, which can work without exposing a local Jenkins server to the internet.
5. Verify checkout, dependency installation, unit and route tests, and archived JUnit results. Retain the build number and tested commit SHA as evidence.

The pipeline has no deployment stage and never reads `.env` from the repository. A local Jenkins instance has not been provisioned by adding this file. The GitHub Actions workflow is a supplemental check, not a replacement for the required Jenkins demonstration.

## Collaboration

Use one feature branch per task, descriptive commits, and pull requests reviewed by another team member before merging. Track the proposed backlog in `docs/BACKLOG.md`. Only record actual sprint meetings, reviews, and member contributions in the final report; do not retrospectively invent activity.

## Scope boundaries

- One manually entered public IPv4 or IPv6 address per lookup.
- Approximate geographic plotting, not physical network topology discovery.
- One authorized sandbox device; read-only interface information.
- One explicitly configured Webex destination and a manual send action.
- Local academic deployment; no user-account system, scanning, persistent lookup history, or enterprise scaling claims.
- Internet access is needed for ipapi.co, Leaflet CDN assets, OpenStreetMap tiles, Webex, and a remote sandbox.

## Documentation

- [Final objectives, scope, and limitations](docs/OBJECTIVES_AND_SCOPE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Backlog](docs/BACKLOG.md)
- [Validation status](docs/VALIDATION.md)
- [Formal Google Doc](https://docs.google.com/document/d/1M-qAz0fNZyrLT2wnoAVdCcKOdcTj6JVGjWInjxk_180)

OpenStreetMap attribution remains visible on the map. Follow the [tile policy](https://operations.osmfoundation.org/policies/tiles/); the application has no bulk download or tile-prefetch feature.
# Versioned milestones

See [CHANGELOG.md](CHANGELOG.md) for actual changes and [docs/SETUP.md](docs/SETUP.md) for live integration requirements. Feature branches are merged through pull requests after automated tests. Tested `main` versions receive immutable annotated tags and GitHub prereleases; these are code milestones, not claims that external services were verified.

For a labeled rehearsal without Cisco/Webex credentials:

```powershell
./scripts/setup.ps1
./scripts/start.ps1 -Demo
```

Demo mode uses synthetic fixtures for three sample addresses, parses local YANG-model XML and previews notifications without sending. Leaflet and map tiles still need internet; missing map assets do not block address details. `./scripts/start.ps1` starts live mode. Read the [video and version-control guide](docs/VIDEO_GUIDE.md) before recording.

The browser suite runs in GitHub Actions and checks actual Flask/JavaScript interaction with synthetic services and placeholder map tiles. Its screenshots are available in the workflow artifacts; they are UI test evidence, not proof of a live Cisco or Webex connection.
