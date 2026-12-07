pipeline {
    agent any
    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 15, unit: 'MINUTES')
        skipDefaultCheckout(true)
    }
    // Polling works when a local Jenkins server cannot receive GitHub webhooks.
    // Configure Pipeline from SCM and run the job once to install this trigger.
    triggers { pollSCM('H/5 * * * *') }
    stages {
        stage('Checkout') { steps { checkout scm } }
        stage('Install dependencies') {
            steps {
                script {
                    if (isUnix()) {
                        sh 'python3 -m venv .venv'
                        sh '.venv/bin/python -m pip install -r requirements-dev.txt'
                    } else {
                        bat 'python -m venv .venv'
                        bat '.venv\\Scripts\\python.exe -m pip install -r requirements-dev.txt'
                    }
                }
            }
        }
        stage('Unit and route tests') {
            steps {
                script {
                    if (isUnix()) {
                        sh '.venv/bin/python -c "import flask, dotenv, requests, ncclient, waitress, xmlrunner"'
                        sh '.venv/bin/python -m xmlrunner discover -s tests -o reports'
                    } else {
                        bat '.venv\\Scripts\\python.exe -c "import flask, dotenv, requests, ncclient, waitress, xmlrunner"'
                        bat '.venv\\Scripts\\python.exe -m xmlrunner discover -s tests -o reports'
                    }
                }
            }
            post { always { junit testResults: 'reports/*.xml', allowEmptyResults: false } }
        }
    }
    // No automatic deployment or live notifications from CI.
}
