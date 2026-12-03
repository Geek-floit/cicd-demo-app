pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL',   defaultValue: 'https://github.com/Geek-floit/cicd-demo-app.git', description: 'URL Fork-репозитория')
        string(name: 'GIT_BRANCH', defaultValue: 'master',      description: 'Ветка для Checkout')
        booleanParam(name: 'RUN_TESTS', defaultValue: true,     description: 'Запускать тесты')
        booleanParam(name: 'DEPLOY',    defaultValue: false,    description: 'Разрешить локальный деплой')
        string(name: 'APP_PORT',        defaultValue: '18080',  description: 'Порт хоста (1024-65535)')
    }

    environment {
        IMAGE_NAME = "student-app"
        SHORT_SHA  = ""
        FULL_SHA   = ""
        FULL_IMAGE = ""
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    if (!params.REPO_URL?.trim() || !params.GIT_BRANCH?.trim()) {
                        error "REPO_URL и GIT_BRANCH не могут быть пустыми"
                    }
                    checkout([$class: 'GitSCM',
                        branches: [[name: "*/${params.GIT_BRANCH}"]],
                        userRemoteConfigs: [[url: params.REPO_URL]]
                    ])
                    def fullSha = sh(returnStdout: true, script: 'git rev-parse HEAD').trim()
                    def shortSha = sh(returnStdout: true, script: 'git rev-parse --short HEAD').trim()
                    env.FULL_SHA  = fullSha
                    env.SHORT_SHA = shortSha
                    echo "Branch: ${params.GIT_BRANCH}, Commit: ${fullSha}, Build: ${env.BUILD_NUMBER}"
                }
            }
        }

        stage('Validate') {
            steps {
                script {
                    for (f in ['src/calculator.py', 'src/app.py', 'tests/', 'requirements.txt', 'Dockerfile', 'Jenkinsfile', 'ansible/deploy.yml']) {
                        if (!fileExists(f)) {
                            error "Отсутствует обязательный файл/каталог: ${f}"
                        }
                    }
                    def port = params.APP_PORT?.trim()
                    if (!port?.isInteger() || port.toInteger() < 1024 || port.toInteger() > 65535) {
                        error "APP_PORT должен быть целым числом от 1024 до 65535, получено: '${port}'"
                    }
                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error "DEPLOY=true при RUN_TESTS=false недопустим: сначала включите тесты"
                    }
                    echo "Validate пройден: порт ${port}, условия DEPLOY/RUN_TESTS согласованы"
                }
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    /var/lib/jenkins/venv-cicd/bin/python -m flake8 src tests
                '''
            }
        }

        stage('Test') {
            when { expression { params.RUN_TESTS } }
            steps {
                sh '''
                    /var/lib/jenkins/venv-cicd/bin/coverage run -m unittest discover -s tests -v
                    /var/lib/jenkins/venv-cicd/bin/coverage xml -o coverage.xml
                '''
            }
        }

        stage('Build Image') {
            steps {
                script {
                    def fullSha = sh(returnStdout: true, script: 'git rev-parse HEAD').trim()
                    def shortSha = sh(returnStdout: true, script: 'git rev-parse --short HEAD').trim()
                    
                    def imgTag = "student-app:${env.BUILD_NUMBER}-${shortSha}"
                    
                    sh """
                        docker build -t ${imgTag} .
                        echo "SHA=${fullSha}" > build-info.txt
                        echo "BRANCH=${params.GIT_BRANCH}" >> build-info.txt
                        echo "BUILD_NUMBER=${env.BUILD_NUMBER}" >> build-info.txt
                        echo "IMAGE=${imgTag}" >> build-info.txt
                    """
                   
                    env.IMAGE_TAG_FOR_DEPLOY = imgTag
                    echo "Собран образ: ${imgTag}"
                }
            }
        }

        stage('Deploy') {
            when { expression { params.DEPLOY } }
            steps {
                script {
                    def pureTag = env.IMAGE_TAG_FOR_DEPLOY.replace('student-app:', '')
                    
                    withEnv(["TAG=${pureTag}", "PORT=${params.APP_PORT}"]) {
                        sh '''
                            /var/lib/jenkins/venv-cicd/bin/ansible-playbook -i localhost, -c local ansible/deploy.yml \
                                -e "image_name=student-app" \
                                -e "image_tag=${TAG}" \
                                -e "app_port=${PORT}" \
                                -e "ansible_python_interpreter=/var/lib/jenkins/venv-cicd/bin/python"
                        '''
                    }
                }
            }
        }

        

        stage('Verify') {
            when { expression { params.DEPLOY } }
            steps {
                sh '''
                    curl --fail --retry 5 --retry-delay 2 \
                        http://127.0.0.1:${APP_PORT}/health
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'build-info.txt, coverage.xml', allowEmptyArchive: true
            echo "Итоговый статус Pipeline: ${currentBuild.currentResult}"
        }
        failure {
            echo "Pipeline завершился с ошибкой. Проверьте Console Output."
        }
    }
}
