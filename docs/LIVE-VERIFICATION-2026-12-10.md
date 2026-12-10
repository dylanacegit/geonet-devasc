# Live verification — December 10, 2026

All times below use Philippine time (UTC+08:00). Application source: `f9557ed684e6b12e1dec6c7102484409de856d21`, version 0.3.0. This record describes observed results, not guarantees of future availability.

## Local installation and tests

The Windows Python 3.14 dependency bundle from [Actions run 47782591524](https://github.com/dylanacegit/geonet-devasc/actions/runs/47782591524) was installed into the laptop's project virtual environment after manifest verification. Python 3.14.10 ran all 56 unit and route tests successfully with zero skips. The user started `run.py`; Waitress served the application at `http://127.0.0.1:8080/`.

## Live HTTPS geolocation

Both browser lookups reported ipapi.co as the source and displayed map markers:

| Input | Returned network | Returned location | Returned coordinates |
|---|---|---|---|
| `8.8.8.8` | Google LLC, AS15169 | Mountain View, California, United States | 37.42301, -122.083352 |
| `2606:4700:4700::1111` | Cloudflare, Inc., AS13335 | San Francisco, California, United States | 37.77493, -122.41942 |

These are approximate provider estimates. They are not verified physical addresses. The results were obtained in live mode, without the synthetic-data banner.

## Live Webex delivery

- Bot: **GeoNet Notifier**, `geonet-dylanacegit@webex.bot`.
- Destination: **GeoNet Project Demo**, a dedicated group space created for the project.
- Webex's official Memberships API confirmed the bot as a non-moderator member. The web client's directory search did not initially recognize the registered bot address.
- The bot token and room ID were saved only in the ignored local `.env`. They are intentionally absent from this record.
- After restarting GeoNet, the user triggered an `8.8.8.8` notification through the dashboard.
- The resulting message was independently observed in the destination space at **12:30 PM**, with GeoNet Notifier as the sender. It contained the IP, IP version, city, region, country, network organization, ASN, timezone, coordinates, and approximate-location disclaimer.
- The user also confirmed receipt. This establishes one completed end-to-end notification flow. No CI test sent this message.
- Webhooks are unnecessary for the implemented outbound notification feature; receiving bot commands is outside this flow.

## Still pending

- A current authorized Cisco reservation, local NETCONF credentials, trusted SSH host-key enrollment, and a successful read-only device retrieval. Record the actual device model, software release, and supported model revision after verification. The December 7 reservation has expired.
- A running Jenkins installation, repository credentials, a successful build, and evidence that a later commit triggers testing.
- The team's real Scrum roles, sprint records, teammate code reviews, and final video.

GitHub Actions results do not substitute for an executed Jenkins job. Bot membership and configuration flags alone do not substitute for delivered-message evidence.
