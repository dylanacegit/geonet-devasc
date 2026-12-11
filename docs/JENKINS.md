# Jenkins setup and evidence

Job GeoNet build #1 completed successfully on December 10, 2026, at commit `f9557ed684e6b12e1dec6c7102484409de856d21`. JUnit reported 56 passed, 0 failed, and 0 skipped. See [validation records](VALIDATION.md).

1. Install a Java runtime supported by your selected Jenkins release, Git and Python 3.12 or newer on the Jenkins host.
2. Download the current stable Jenkins WAR from https://www.jenkins.io/download/ and verify its SHA-256 against the checksum linked by Jenkins. Keep the WAR outside version control.
3. Start it from this repository:

```powershell
./scripts/start-jenkins.ps1 -WarPath 'C:\path\to\jenkins.war'
```

If the `java` command on PATH hangs or selects an incompatible runtime, supply the installed executable explicitly. The development computer's JDK 25.0.1 executable was verified with `-version`; this is a runtime check, not a Jenkins build:

```powershell
./scripts/start-jenkins.ps1 -WarPath '.local/jenkins.war' -JavaPath 'C:\Program Files\Java\jdk-25\bin\java.exe'
```

4. Open http://127.0.0.1:8081. Follow the normal unlock wizard, install suggested plugins (including Git, Pipeline and JUnit), and create your own administrator. Do not record the unlock password or disable authentication. Jenkins uses port 8081 so GeoNet can keep port 8080.
5. Public repository checkout does not require a GitHub credential. An existing Jenkins job may retain its stored read-only credential. Keep tokens in Jenkins Credentials and out of clone URLs and pipeline code.
6. Create a **Pipeline** job named `GeoNet`. Choose **Pipeline script from SCM**, Git, repository `https://github.com/dylanacegit/geonet-devasc.git`, credentials only if required, branch `*/main`, script path `Jenkinsfile`.
7. Select **Build Now**. Confirm Checkout, Install dependencies and Unit and route tests succeed. Open **Test Result** for JUnit results. The pipeline installs a polling trigger after its first run and checks for changes approximately every five minutes.
8. For the video, show a real feature branch/PR merge, then the corresponding Jenkins build and commit SHA. Keep the build URL/number in the report. If using a multibranch pipeline, install its GitHub branch-source plugin and configure branch discovery separately.

Do not expose this local Jenkins server to the internet. Polling avoids the need for public webhooks. No live NETCONF or Webex secrets are required for the automated tests. The pipeline tests code; it does not deploy the app.

Official installation reference: https://www.jenkins.io/doc/book/installing/war-file/
