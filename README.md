# GeoNet

[![Python and browser tests](https://github.com/dylanacegit/geonet-devasc/actions/workflows/tests.yml/badge.svg)](https://github.com/dylanacegit/geonet-devasc/actions/workflows/tests.yml)

GeoNet is an IP geolocation and network information dashboard developed for **IT26210 – DEVASC** at the **University of Santo Tomas**. It combines public-IP lookup, an approximate geographic map, read-only network-device information, and Webex summaries in one local web application.

**Repository:** https://github.com/dylanacegit/geonet-devasc

## Features

- Validate public IPv4 and IPv6 addresses and retrieve location, timezone, ASN, and network organization from ipapi.co.
- Plot available coordinates with Leaflet and OpenStreetMap.
- Retrieve interface information from an authorized Cisco IOS XE device using NETCONF and the `ietf-interfaces` YANG model.
- Send the latest successful lookup to a configured Webex space when the user selects the send button.
- Download the current lookup as JSON, including its source, application version, and mode.
- Rehearse with labeled synthetic data without contacting ipapi.co, Cisco, or Webex.

## Technology

| Component | Technology |
| --- | --- |
| Application | Python 3.12+, Flask, Waitress |
| Browser interface | HTML, CSS, JavaScript, Leaflet 1.9.4 |
| Geolocation | ipapi.co HTTPS REST API |
| Map tiles | OpenStreetMap |
| Network device | ncclient, NETCONF over SSH, `ietf-interfaces` |
| Notifications | Webex Messaging REST API |
| Verification | unittest, Playwright/Chromium, GitHub Actions, Jenkins |

## Run on Windows

Install Python 3.12 or later and Git, then run these commands in PowerShell:

```powershell
git clone https://github.com/dylanacegit/geonet-devasc.git
cd geonet-devasc
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe run.py
```

Open **http://127.0.0.1:8080**. The server runs on localhost with debug mode disabled. Copy the environment template only during initial setup; preserve an existing `.env` when updating.

### Rehearsal mode

```powershell
$env:GEONET_DEMO = 'true'
.\.venv\Scripts\python.exe run.py
```

Try `8.8.8.8` or `2606:4700:4700::1111`. Use `8.8.4.4` to show a result without coordinates. The dashboard displays a demo banner, sample interfaces, and a notification preview. Leaflet assets and map tiles still require internet. To return to live mode, stop the server, set `$env:GEONET_DEMO = 'false'`, and restart it.

## Configure live services

Enter settings in the local `.env` file, which is excluded from Git.

| Variable | Purpose | Default |
| --- | --- | --- |
| `IPAPI_KEY` | Optional ipapi.co account key | Empty |
| `NETCONF_HOST` | Authorized sandbox hostname | Empty |
| `NETCONF_PORT` | NETCONF SSH port | `830` |
| `NETCONF_USERNAME` | Sandbox username | Empty |
| `NETCONF_PASSWORD` | Sandbox password | Empty |
| `NETCONF_TIMEOUT` | Device timeout in seconds | `15` |
| `WEBEX_ACCESS_TOKEN` | Authorized Webex bot or user token | Empty |
| `WEBEX_ROOM_ID` | Destination Webex space | Empty |
| `GEONET_DEMO` | Enable synthetic rehearsal data | `false` |

For NETCONF, use current Cisco DevNet reservation details and complete its VPN requirements if applicable. Verify the SSH fingerprint through a trusted source and enroll the key in your account's SSH `known_hosts` file. GeoNet keeps host-key verification enabled and only issues a read-only `get` operation.

For Webex, add the bot or authorized user to the destination space. Complete a lookup, then select **Send summary to Webex**. If a send times out, check the space before retrying.

Restart GeoNet after changing configuration. See [setup instructions](docs/SETUP.md) for integration details and the Windows Python 3.14 offline installation option.

## Tests

Run the Python suite:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The suite contains **57 tests** covering address validation, HTTP handling, NETCONF serialization/parsing, Webex requests, session protection, routes, exports, and demo isolation. External transports are mocked.

The browser suite contains **6 Chromium tests**. To run it locally, also install Node.js/npm and the browser dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install 'playwright>=1.50,<2'
.\.venv\Scripts\python.exe -m playwright install chromium
npm install --prefix .local/browser-assets --no-save leaflet@1.9.4
.\.venv\Scripts\python.exe -m unittest discover -s e2e -v
```

Browser tests use Flask in demo mode, Leaflet, and placeholder tiles. Screenshots are written to `reports/browser/`.

## Continuous integration

GitHub Actions runs the Python suite on Python 3.12 and 3.14 and runs the Chromium suite. Successful checks on `main` publish a versioned academic prerelease. A separate Windows workflow builds and verifies an offline dependency bundle.

Jenkins checks out the source, installs dependencies, runs the Python suite, and publishes JUnit results. SCM polling checks for changes approximately every five minutes. The pipeline does not deploy the application. [Jenkins setup and evidence](docs/JENKINS.md) and [validation records](docs/VALIDATION.md) identify the revisions tested.

## Project structure

| Path | Contents |
| --- | --- |
| `geonet/services.py` | IP lookup, HTTPS requests, Webex, NETCONF, XML parsing |
| `geonet/web.py` | Flask routes, request validation, session handling |
| `geonet/readiness.py` | Configuration status and application version |
| `geonet/demo.py` | Synthetic rehearsal data |
| `geonet/templates/`, `geonet/static/` | Dashboard and browser assets |
| `tests/`, `e2e/` | Python and browser tests |
| `scripts/` | Setup, startup, and offline installation helpers |
| `docs/` | Architecture, setup, backlog, validation, presentation guide |
| `Jenkinsfile`, `.github/workflows/` | Verification pipelines |

## Team

| Member | Role |
| --- | --- |
| Dylan Ace Eisley Garcia | Developer and Recorder |
| Josh Charles Ong | Scrum Leader and QA |
| Miguel Paolo Yanto | Developer |

## Documentation and presentation

- [Formal project documentation](https://docs.google.com/document/d/1M-qAz0fNZyrLT2wnoAVdCcKOdcTj6JVGjWInjxk_180/edit)
- [Architecture and API routes](docs/ARCHITECTURE.md)
- [Objectives and scope](docs/OBJECTIVES_AND_SCOPE.md)
- [Product backlog](docs/BACKLOG.md)
- [Video pitch guide](docs/VIDEO_GUIDE.md)
- [Video description with repository link](docs/VIDEO_DESCRIPTION.md)
- [Version history](CHANGELOG.md)

## Limitations

IP geolocation is approximate and does not identify a person's physical address. GeoNet inspects one configured lab device and does not scan networks, discover topology, or change device configuration. It has no user-account system or persistent lookup-history database and is intended for local academic use. API availability, quotas, map assets, and sandbox access depend on their providers.

OpenStreetMap attribution appears on the map. Tile use follows the [OpenStreetMap tile policy](https://operations.osmfoundation.org/policies/tiles/).
