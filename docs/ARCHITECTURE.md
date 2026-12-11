# GeoNet architecture

```mermaid
flowchart TD
    Browser[Local browser] -->|Local HTTP| Flask[Flask and Waitress]
    Browser -->|HTTPS tiles| OSM[OpenStreetMap]
    Flask -->|HTTPS GET| IP[ipapi.co]
    Flask -->|Explicit HTTPS POST| Webex[Webex space]
    Flask -->|NETCONF over SSH| Device[Authorized IOS XE device]
    GitHub[GitHub repository] -->|SCM polling| Jenkins[Jenkins test pipeline]
    Jenkins --> Tests[Mocked Python tests]
```

The dashboard is served only on localhost. External REST integrations use HTTPS; NETCONF uses SSH. GitHub and Jenkins manage and test the source, rather than serving as components of the lookup request path. The map browser requests tiles directly, with OpenStreetMap attribution and the browser's normal caching.

## Routes

| Route | Method | Purpose |
| --- | --- | --- |
| `/` | GET | Dashboard, session, and CSRF token |
| `/health` | GET | Application health only; not external-service readiness |
| `/api/status` | GET | Configuration flags and mode; no live connectivity check |
| `/api/export` | GET | Download the last successful lookup as JSON |
| `/api/lookup` | POST | Validate an IP and retrieve location attributes |
| `/api/notify` | POST | Send the signed session's last result to the configured space |
| `/api/device` | POST | Retrieve read-only interface inventory from the configured host |

All POST requests require same-origin session state, the page CSRF header, and a JSON request. Credentials remain in server environment variables. The browser never chooses a NETCONF host or Webex destination. The signed session temporarily holds the last successful lookup; it is not a persistent lookup-history database.

## Failure behavior

Invalid and non-global addresses are rejected before an external call. Geolocation results must identify the requested IP. Missing fields remain unavailable; incomplete coordinates do not produce a map marker. Authentication failures, rate limits, network failures, malformed responses, unsupported YANG models, and unconfigured services return readable errors. A failed lookup clears the previous result so it cannot be sent accidentally.
