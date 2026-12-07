# Jenkins setup and evidence

This project includes a working pipeline definition; an installed Jenkins server and a successful Jenkins build are separate evidence requirements.

1. Install a supported Java runtime (current Jenkins documentation requires Java 21 or later; check the exact release requirements), Git and Python 3.12 or newer on the Jenkins host.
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
5. In Jenkins Credentials, add a GitHub credential that can read this **private** repository. Use your username and a fine-grained access token limited to repository Contents read access, or an appropriately scoped GitHub App credential. The ChatGPT connector login is not a credential available to Jenkins. Never put a token in the repository URL, Jenkinsfile or console commands.
6. Create a **Pipeline** job named `GeoNet`. Choose **Pipeline script from SCM**, Git, repository `https://github.com/dylanacegit/geonet-devasc.git`, your stored credential, branch `*/main`, script path `Jenkinsfile`.
7. Select **Build Now**. Confirm Checkout, Install dependencies and Unit and route tests succeed. Open **Test Result** for JUnit results. The pipeline installs a polling trigger after its first run and checks for changes approximately every five minutes.
8. For the video, show a real feature branch/PR merge, then the corresponding Jenkins build and commit SHA. Keep the build URL/number in the report. If using a multibranch pipeline, install its GitHub branch-source plugin and configure branch discovery separately.

Do not expose this local Jenkins server to the internet. Polling avoids the need for public webhooks. No live NETCONF or Webex secrets are required for the automated tests. The pipeline tests code; it does not deploy the app.

Official installation reference: https://www.jenkins.io/doc/book/installing/war-file/
