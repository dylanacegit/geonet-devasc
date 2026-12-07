## 1.2 General Objective

To develop GeoNet, a Python-based dashboard that consolidates public IP geolocation, read-only network-device information, and Webex notifications to support network inspection in an academic laboratory, using HTTPS REST APIs, NETCONF, GitHub version control, Scrum practices, and Jenkins automated testing.

## 1.3 Specific Objectives

- To validate public IPv4 and IPv6 address inputs and retrieve their available location and network attributes from ipapi.co through HTTPS requests, with appropriate handling of invalid input, missing data, and service errors.

- To develop a Flask dashboard that displays IP details and plots available geographic coordinates using Leaflet and OpenStreetMap.

- To use Python ncclient and NETCONF over SSH to retrieve supported interface configuration and operational information from one authorized Cisco DevNet IOS XE sandbox device using YANG-modeled data.

- To integrate the Webex Messaging API so that users can send a selected IP lookup summary to a designated team space through an explicit notification action.

- To manage development through Scrum and GitHub branches, commits, and pull requests, and to implement Python unit tests executed through a version-controlled Jenkins pipeline.



# 2. Scopes and Limitations

## 2.1 Scope

GeoNet will be developed as a browser-based application for academic network inspection. Its scope covers manual public-IP lookup, geographic visualization, read-only retrieval from one authorized laboratory device, and user-triggered Webex notifications. The following items define the implementation scope and selected technologies; they do not establish that development or live testing has been completed.

IP lookup: The application will accept one public IPv4 or IPv6 address per lookup, validate its format and address classification, and reject non-global addresses before calling the geolocation service.

REST integration: The application will use ipapi.co as its geolocation provider, send HTTPS requests to the explicit-IP JSON endpoint, and handle timeouts, unsuccessful responses, and unavailable fields.

Dashboard: A Flask interface will display the IP address, IP version, city, region, country, latitude, longitude, timezone, autonomous system number, and network organization when available. Leaflet will display map markers using OpenStreetMap tiles with visible attribution.

Network programmability: Python ncclient will establish a NETCONF-over-SSH session with one Cisco Catalyst 8000V device in the Cisco DevNet IOS XE sandbox. Read-only retrieval will use supported ietf-interfaces data, with server capabilities checked before the request. Device configuration will not be modified.

Webex integration: A user-triggered function will send the current successful lookup summary to one configured Webex space through the Webex Messaging API. Credentials and the destination space will be configured on the server.

Development process: The team will use Scrum-based planning and review, GitHub feature branches and pull requests, and Python unittest. A Jenkinsfile will define automated dependency installation and testing following repository changes; deployment will be performed locally.

Final geolocation provider: ipapi.co, using https://ipapi.co/{ip}/json/ over HTTPS.

Dashboard framework and mapping library: Python Flask with HTML, CSS, and JavaScript; Leaflet 1.9.4 with OpenStreetMap tiles.

Target device model and software version: Cisco Catalyst 8000V running the IOS XE release provisioned by the selected Cisco DevNet sandbox. The exact installed version must be recorded from the active device during integration testing; no specific version has yet been verified.

Authorized laboratory or sandbox: Cisco DevNet Catalyst 8000V / IOS XE sandbox, accessed through its published or reservation-provided connection details.

Deployment environment: A local Windows 11 workstation using Python 3.12 or later, a virtual environment, and Waitress to serve the Flask application on localhost. Jenkins will use a Python-enabled agent; public cloud deployment is outside scope.

## 2.2 Limitations

Geolocation results will represent approximate IP-based locations. They will not verify a person's identity, exact street address, or physical position, and may reflect an ISP, VPN, proxy, or hosting location.

Network mapping will be limited to geographic plotting of looked-up public IP addresses and a separate interface inventory for the sandbox device. Automatic topology discovery, host scanning, packet-route tracing, and traffic monitoring are excluded.

Private, loopback, link-local, multicast, reserved, and other non-global addresses will not be used as public geolocation targets. Sandbox interface addresses will be displayed only as device information.

IPv4 and IPv6 lookup support will apply to manually entered addresses. The application will not automatically identify a visitor's IP address or guarantee that the local network provides both address families.

Live lookups, map tiles, and notifications will depend on internet connectivity and third-party service availability, usage limits, and permissions. Missing provider data will remain unavailable rather than be estimated by the application.

NETCONF access will be limited to one authorized sandbox device and its supported YANG models. Sandbox availability, credentials, network reachability, and device changes may affect integration. Configuration modification and enterprise-wide management are excluded.

Jenkins automation will cover dependency installation and testing. Automatic deployment, production hosting, multi-user access control, persistent lookup-history storage, and enterprise-scale performance validation are outside the current scope.
