// Laboratorium 9 - pelny pipeline ML dla klasyfikatora Wine
// Kontynuacja lab. 8, ta sama instancja Jenkins i obraz CI.
pipeline {
    agent any

    options {
        timestamps()
    }

    parameters {
        string(name: 'MAX_ITER', defaultValue: '1000',
               description: 'Maksymalna liczba iteracji LogisticRegression (liczba dodatnia)')
    }

    environment {
        DATA_PATH = 'data/wine.csv'
        TARGET_COLUMN = 'target'
        TEST_SIZE = '0.2'
        RANDOM_SEED = '42'
        REGULARIZATION_C = '1.0'
        SOLVER = 'lbfgs'
        MIN_ACCURACY = '1.01'  // Do testu awarii zmien na 1.01; nastepnie przywroc 0.90.
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Build') {
            steps {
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
                sh 'uv run --no-project python -m pytest -q'
            }
        }

        stage('Data prep') {
            agent {
                docker {
                    image 'lab08-ium-ml:1.0'
                    reuseNode true
                    args '-u root:root'
                }
            }
            steps {
                sh 'uv run --no-project python prepare_data.py'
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
                // MAX_ITER to jeden parametr liczbowy wykorzystywany podczas treningu.
                sh 'uv run --no-project python train_model.py --max-iter "${MAX_ITER:-1000}"'
            }
        }

        stage('Evaluate') {
            agent {
                docker {
                    image 'lab08-ium-ml:1.0'
                    reuseNode true
                    args '-u root:root'
                }
            }
            steps {
                // Niezerowy kod wyjscia blokuje archiwizacje w post/success.
                sh 'uv run --no-project python evaluate_model.py --min-accuracy "$MIN_ACCURACY"'
            }
        }
    }

    post {
        success {
            archiveArtifacts artifacts: 'model.pkl,metrics.json', fingerprint: true
        }
    }
}
