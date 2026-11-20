pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL',   defaultValue: 'https://github.com/Geek-floit/cicd-demo-app.git', description: 'Ссылка на репозиторий')
        string(name: 'GIT_BRANCH', defaultValue: 'master', description: 'Ветка для сборки')
        booleanParam(name: 'RUN_TESTS', defaultValue: true, description: 'Выполнять unit-тесты?')
    }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '10'))
        skipDefaultCheckout(true)
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    checkout([$class: 'GitSCM',
                        branches: [[name: "*/${params.GIT_BRANCH}"]],
                        userRemoteConfigs: [[url: params.REPO_URL]]
                    ])
                    env.GIT_SHA = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
                    echo "Branch: ${params.GIT_BRANCH}"
                    echo "Commit SHA: ${env.GIT_SHA}"
                }
            }
        }

        stage('Validate') {
            steps {
                sh '''
                    set -e
                    echo "== Validate project structure =="
                    for item in README.md requirements.txt src tests; do
                        if [ ! -e "$item" ]; then
                            echo "ERROR: missing required item: $item"
                            exit 1
                        fi
                        echo "OK: $item"
                    done
                '''
            }
        }

        stage('Test') {
            when { expression { params.RUN_TESTS } }
            steps {
                sh 'python3 -m unittest discover -s tests -v'
            }
        }

        stage('Build') {
            steps {
                sh '''
                    set -e
                    rm -rf build && mkdir -p build
                    
                    {
                        echo "BUILD_NUMBER=${BUILD_NUMBER}"
                        echo "COMMIT_SHA=$(git rev-parse HEAD)"
                        echo "BRANCH=${GIT_BRANCH}"
                    } > build-info.txt
                    
                    cp -r README.md requirements.txt src build/ 2>/dev/null || true
                    cp build-info.txt build/build-info.txt
                    
                    tar -czf app.tar.gz -C build .
                    echo "Archive contents:"
                    tar -tzf app.tar.gz
                '''
            }
        }

        stage('Archive') {
            steps {
                archiveArtifacts artifacts: 'app.tar.gz', fingerprint: true
            }
        }
    }

    post {
        success {
            echo "=== BUILD SUCCESS: job=${env.JOB_NAME}, build=#${env.BUILD_NUMBER}, branch=${params.GIT_BRANCH} ==="
        }
        failure {
            echo "=== BUILD FAILURE: job=${env.JOB_NAME}, build=#${env.BUILD_NUMBER}, branch=${params.GIT_BRANCH} ==="
        }
        always {
            echo "=== Build ${env.BUILD_NUMBER} finished with status: ${currentBuild.currentResult} ==="
        }
    }
}
