pipeline {
    agent { label 'simplecar-ci' }
    options {
        timeout(time: 30, unit: 'MINUTES')
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '15', artifactNumToKeepStr: '5'))
        timestamps()
    }
    triggers { pollSCM('H/5 * * * *') }
    environment {
        SIMPLECAR_HARDWARE_MODE = 'simulation'
        SIMPLECAR_SENSOR_PROFILE = 'dummy'
        SIMPLECAR_RECORD_BRIDGE_ENABLED = '0'
        SIMPLECAR_AUTH_TOKEN = ''
        PYTHONUTF8 = '1'
    }
    stages {
        stage('Prepare') {
            steps {
                sh 'python3 tools/bootstrap.py --setup-only --dev'
            }
        }
        stage('Python gates') {
            steps { sh '.venv/bin/python tools/check.py python' }
        }
        stage('Frontend gates') {
            steps { sh '.venv/bin/python tools/check.py frontend' }
        }
        stage('Dependency audit') {
            steps {
                sh '.venv/bin/python -m pip_audit'
                sh '.venv/bin/python tools/audit_frontend.py'
            }
        }
        stage('Simulation smoke') {
            steps { sh '.venv/bin/python tools/check.py smoke' }
        }
        stage('Package delivery') {
            steps {
                sh '.venv/bin/python tools/build_release.py'
                archiveArtifacts artifacts: 'artifacts/*', fingerprint: true
            }
        }
    }
    post {
        always {
            junit testResults: 'reports/pytest.xml', allowEmptyResults: true
            archiveArtifacts artifacts: 'reports/*.xml', allowEmptyArchive: true
        }
    }
}
