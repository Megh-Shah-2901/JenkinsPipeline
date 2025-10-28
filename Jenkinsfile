pipeline {
    agent {
        node {
            label 'local'
            customWorkspace '/Users/meghshah/Megh Data/B.TECH Folder/Sem 7/MLOps/Practical 3/WebApp_DB_Micro'
        }
    }

    stages {
        stage('Show Workspace') {
            steps {
                sh 'pwd'
                sh 'ls -la'
            }
        }

        stage('Build') {
            steps {
                // Build docker images using docker-compose
                sh 'docker compose build --no-cache'
            }
        }

        stage('Run Tests & Deploy') {
            steps {
                // Start services in the background
                sh 'docker compose up -d'
                sh 'docker ps -a'

                // Run tests inside disposable containers based on the built images.
                // web and db test suites are expected to be installed into the images
                sh 'docker compose run --rm web pytest -q'
                sh 'docker compose run --rm db pytest -q'
            }
        }
    }
}
