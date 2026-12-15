// Laboratorium 8 - Jenkins Pipeline (projekt Wine z lab. 5)
// Jenkins uruchamia Dockera przez wtyczke Docker Pipeline.
pipeline {
    agent any

    options {
        timestamps()
    }

    environment {
        DATA_PATH = 'data/wine.csv'
        TARGET_COLUMN = 'target'
        TEST_SIZE = '0.2'
        RANDOM_SEED = '42'
        MODEL_TYPE = 'logistic_regression'
        MODEL_PATH = 'models/wine_model.joblib'
        RESULTS_PATH = 'results/wyniki.txt'
        MAX_ITER = '1000'
        REGULARIZATION_C = '1.0'
        SOLVER = 'lbfgs'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build') {
            steps {
                // Obraz CI dziedziczy po lokalnym obrazie lab05-ium-train:1.0.
                // Zaleznosci z requirements.txt instaluje uv w Dockerfile.jenkins.
                sh 'docker build -t lab05-ium-train:1.0 -f Dockerfile .'
                sh 'docker build -t lab08-ium-ml:1.0 -f Dockerfile.jenkins .'
            }
        }

        stage('Lint') {
            agent {
                docker {
                    image 'lab08-ium-ml:1.0'
                    reuseNode true
                    args '-u root:root'
                }
            }
            steps {
                sh 'uv run --no-project ruff format --check .'
                sh 'uv run --no-project ruff check .'
            }
        }

        stage('Test') {
            agent {
                docker {
                    image 'lab08-ium-ml:1.0'
                    reuseNode true
                    args '-u root:root'
                }
            }
            steps {
                sh 'uv run --no-project python -m pytest -v'
            }
        }

        stage('Train') {
            agent {
                docker {
                    image 'lab08-ium-ml:1.0'
                    reuseNode true
                    args '-u root:root'
                }
            }
            steps {
                sh 'uv run --no-project python train.py'
                sh 'uv run --no-project python evaluate.py'
                // Model z lab. 5 jest zapisywany przez joblib; plik archiwalny ma nazwe model.pkl.
                sh 'cp models/wine_model.joblib model.pkl'
            }
        }
    }

    post {
        success {
            archiveArtifacts artifacts: 'model.pkl', fingerprint: true
        }
    }
}

