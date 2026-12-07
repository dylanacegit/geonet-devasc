# Validation status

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

## Required before claiming completion

- Reproduce the passing test suite in the team's own configured environment.
- Start the application and verify desktop/mobile layout, loading states, errors, and map attribution.
- Check one live public IPv4 lookup and one live public IPv6 lookup, and invalid/private-address rejection.
- Configure the sandbox; record its actual model, IOS XE version, module revision, and successful NETCONF output.
- Configure a Webex identity and room, then explicitly send and verify a summary.
- Configure and run Jenkins, then verify a code change triggers a build.
- Record real teamwork and code-review evidence, and complete the final demonstration.

The presence of a Jenkinsfile or workflow definition is not evidence that a Jenkins job has run. GitHub Actions, when run, provides supplemental evidence only. No live credentials or messages are used by automated tests.
