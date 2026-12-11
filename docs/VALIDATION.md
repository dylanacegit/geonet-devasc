# Validation records

## Automated checks

| Revision or milestone | Result | Evidence |
| --- | --- | --- |
| Initial implementation, `edb7b2d` | 32 tests passed on Python 3.12 and 3.14 | [Run 47726851099](https://github.com/dylanacegit/geonet-devasc/actions/runs/47726851099) |
| Readiness and setup | 39 tests passed on Python 3.12 and 3.14 | [Run 47728247206](https://github.com/dylanacegit/geonet-devasc/actions/runs/47728247206) |
| Rehearsal, export, and packaging, `abb3638` | 56 Python tests per runtime and 6 Chromium tests passed | [Run 47782590962](https://github.com/dylanacegit/geonet-devasc/actions/runs/47782590962) |
| Windows offline bundle, `abb3638` | Offline installation and 56 tests passed on the Windows runner | [Run 47782591524](https://github.com/dylanacegit/geonet-devasc/actions/runs/47782591524) |
| NETCONF correction, `f8617e0` | Python and browser workflow succeeded; Python suite increased to 57 tests | [Run 48476102349](https://github.com/dylanacegit/geonet-devasc/actions/runs/48476102349) |

Python tests mock external transports. Browser tests run Flask and JavaScript in labeled demo mode with Leaflet and placeholder tiles. They cover IPv4/IPv6 lookup, invalid input, missing coordinates, interface output, notification previews, JSON export, and mobile layout.

## Jenkins

On December 10, 2026, job **GeoNet**, build **#1**, completed with **SUCCESS** for main commit `f9557ed684e6b12e1dec6c7102484409de856d21`. JUnit reported **56 passed, 0 failed, 0 skipped**. Checkout, dependency installation, and test reporting completed.

The build ran at `http://127.0.0.1:8081/job/GeoNet/1/`, accessible from the workstation. Its revision predates the NETCONF serializer regression test and is retained as a historical result.

## Live integration observations

Recorded project demonstrations include public IPv4/IPv6 lookup and maps, a received Webex summary, and read-only NETCONF retrieval after the namespace correction. The saved NETCONF output reports 11 interfaces. These observations are separate from mocked CI results.

The exact device-reported IOS XE version and YANG module revision were not captured. The sandbox key was enrolled through trust on first use; independent fingerprint confirmation is not recorded. Repeat live checks when the sandbox or credentials change.

## Final submission

The [Actions page](https://github.com/dylanacegit/geonet-devasc/actions) identifies the tested final commit. Keep the Jenkins build number and commit alongside its test count. The [video description](VIDEO_DESCRIPTION.md) includes the repository URL. Add the recording's published URL to the formal report when available.
