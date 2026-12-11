# Changelog

Versions describe actual repository changes. They do not certify live service availability.

## 0.3.2 - Submission documentation and source cleanup

- Rewrote the README with installation, configuration, testing, architecture, team roles, and project links.
- Added a video description containing the repository and formal documentation URLs.
- Updated validation and Jenkins records to reflect completed checks and live demonstrations.
- Removed source comments and docstrings while preserving application behavior and test coverage.

## 0.3.1 - NETCONF request namespace correction

- Qualified the subtree filter with the NETCONF base namespace. The previous unqualified filter could be rejected by IOS XE with `unknown-element` after successful authentication and capability exchange.
- Added a regression test through ncclient's actual get-request serializer, checking the filter namespace and both ietf-interfaces subtrees. The test reproduced the defect before the fix.
- SSH host-key verification and read-only retrieval remain enabled. The subsequent recorded sandbox retrieval returned 11 interfaces.

## 0.3.0 - Rehearsal and browser verification

- Added explicit synthetic demo mode with IPv4/IPv6 samples, missing-coordinate behavior, sample YANG XML and a Webex preview that never sends.
- Added lookup JSON downloads with source, mode and version labels.
- Added browser integration tests for desktop/mobile, map markers, failure recovery, exports and previews.
- Added HTTPS transport regression tests and a video/version-control guide.
- Release tagging now also requires browser tests to pass.

## 0.2.0 - Readiness and installation

- Added version display and credential-free configuration status.
- Handled malformed CSRF tokens and API HTTP errors consistently.
- Added repeatable Windows setup/start scripts and live integration instructions.
- Expanded configuration and route regression tests.

## 0.1.0 - Initial application

- Flask dashboard, validated IPv4/IPv6 HTTPS lookups and Leaflet map.
- Read-only NETCONF interface retrieval and user-triggered Webex summaries.
- Python tests, Jenkinsfile and GitHub Actions on Python 3.12 and 3.14.
- Baseline commit: `7e71acc677dd4412529689f1bf3d24063c1a3279`.
