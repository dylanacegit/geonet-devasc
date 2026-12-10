# Validation status

## Current status — December 10, 2026

Local installation and all 56 Python tests (zero skips), live IPv4/IPv6 lookups, and user-triggered Webex delivery have now been verified. See [the dated live verification record](LIVE-VERIFICATION-2026-12-10.md). NETCONF, Jenkins execution, and team process evidence remain pending. The December 7 entries below are historical observations, not the current completion checklist.

## GitHub Actions verification

On December 7, 2026, all 32 tests passed with zero skips on both Python 3.12 and Python 3.14 after installing the full dependencies. This includes 24 service tests and 8 Flask route tests.

- Tested application commit: `edb7b2d15176c9826cd801d9553ba9c1e00e0d9b`.
- [GitHub Actions run 1](https://github.com/dylanacegit/geonet-devasc/actions/runs/47726851099).
- Both dependency-installation and dependency-import checks passed.

These tests use mocked external services. They establish automated application behavior, not live ipapi.co, NETCONF, Webex, or Jenkins connectivity.

## Earlier local verification

Local verification performed on December 7, 2026 with Python 3.14.10:

- 24 service unit tests passed using mocked HTTP and NETCONF dependencies.
- 8 Flask route tests were discovered but skipped because Flask and python-dotenv were unavailable.
- Python compilation and JavaScript syntax checks passed.

Package installation could not reach PyPI from the authoring workspace because DNS/network access failed. The full dependency-installed suite was subsequently verified on GitHub as recorded above. Browser layout, live ipapi.co requests, the actual sandbox connection, and Webex delivery have not yet been verified.

## Outstanding acceptance work (updated December 10)

- [x] Reproduce the passing test suite locally: all 56 tests passed on December 10.
- Start the application and verify desktop/mobile layout, loading states, errors, and map attribution.
- [x] Verify live public IPv4 and IPv6 lookups. Invalid/private-address rejection is covered by automated tests; capture it in the final demonstration.
- Configure the sandbox; record its actual model, IOS XE version, module revision, and successful NETCONF output.
- [x] Configure Webex and verify the user-triggered summary in the destination space on December 10.
- Configure and run Jenkins, then verify a code change triggers a build.
- Record real teamwork and code-review evidence, and complete the final demonstration.

The presence of a Jenkinsfile or workflow definition is not evidence that a Jenkins job has run. GitHub Actions, when run, provides supplemental evidence only. No live credentials or messages are used by automated tests.
# Versioned verification

- v0.2.0: PR #1 passed its Python 3.12 and 3.14 checks (39 tests per runtime): https://github.com/dylanacegit/geonet-devasc/actions/runs/47728247206
- v0.3.0 suite: 56 Python unit/route tests and 6 Chromium browser tests. Consult the corresponding PR checks and release workflow for executed results.
- Browser checks use the real Flask server in explicit demo mode, the actual Leaflet library, and placeholder tiles. They cover IPv4/IPv6, invalid input, missing coordinates, preview, JSON export and mobile overflow. They do not establish live external-service success.
- This workspace cannot currently download dependencies or Jenkins because outbound name resolution fails. No local Jenkins server or authenticated application connection to Cisco/Webex has been verified. Live evidence remains pending in SETUP.md.

## Windows installation preparation, December 7, 2026

- [Windows offline dependencies run 47782591524](https://github.com/dylanacegit/geonet-devasc/actions/runs/47782591524) succeeded for commit `abb3638bc6177c4f9f5ee259a509580f99aaf808`. A fresh Windows Python 3.14 virtual environment installed the generated wheels with no package-index access and passed all 56 Python tests. This ran on GitHub's runner, not the team's laptop.
- [Python and browser verification run 47782590962](https://github.com/dylanacegit/geonet-devasc/actions/runs/47782590962) also succeeded for that commit.
- The local Java executable `C:\Program Files\Java\jdk-25\bin\java.exe` reported JDK 25.0.1. The generic PATH launcher hung, so the Jenkins start script accepts an explicit Java path.
- Cisco's authenticated reservation portal displayed an active Catalyst 8000v Always On reservation, hostname `devnetsandboxiosxec8k.cisco.com`, NETCONF port 830, and advertised IOS XE release 17.12.02. This records portal information only; device capabilities, actual device-reported release, trusted SSH host key, and NETCONF output remain unverified. Reservation credentials are temporary and must stay out of Git.
- Local dependency installation remains pending: the browser download security check could not complete after the browser connection disconnected. No dependency download, credential installation, or local Jenkins build is claimed from that attempt.
