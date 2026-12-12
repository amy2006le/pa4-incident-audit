pipeline {
    agent any
    environment {
        SEED = '27'
    }
    triggers {
        pollSCM('* * * * *')
    }
    stages {
        stage('Install') {
            steps {
                sh 'python3 -m venv .venv && .venv/bin/pip install -q pytest'
            }
        }
        stage('Test') {
            steps {
                sh '.venv/bin/pytest -q'
            }
        }
        stage('Build image') {
            steps {
                sh 'docker build --build-arg SEED=$SEED -t bytown-linkwatch:seed-$SEED .'
            }
        }
    }
    post {
        always {
            echo "Pipeline finished for seed ${SEED}"
        }
    }
}
