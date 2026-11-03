pipeline {
    agent any
    
    environment {
        PROJECT_NAME = 'lab2-vcs'
        PYTHON_VERSION = '3.11'
    }
    
    stages {
        stage('Checkout') {
            steps {
                echo "Клонирование проекта ${env.PROJECT_NAME}..."
                checkout scm
            }
        }
        stage('Setup') {
            steps {
                echo 'Установка зависимостей...'
                bat 'python -m pip install -r requirements.txt || exit 0'
            }
        }
        stage('Lint') {
            steps {
                echo 'Статический анализ...'
                // Устанавливаем все инструменты анализа (на случай, если их нет в requirements.txt)
                bat 'python -m pip install pylint flake8 mypy bandit || exit 0'
                
                // 1. Pylint
                bat 'python -m pylint backup_system.py --fail-under=7.0 || exit 0'
                
                // 2. Flake8
                bat 'python -m flake8 backup_system.py --max-line-length=100 || exit 0'
                
                // 3. Mypy
                bat 'python -m mypy backup_system.py || exit 0'
                
                // 4. Bandit (исключаем папку env и сохраняем отчет в JSON)
                // В Windows пути пишутся через обратный слэш, но для Python лучше использовать прямой
                bat 'python -m bandit -r ./ -x ./env -f json -o bandit_report.json || exit 0'
            }
            post {
                always {
                    // Сохраняем отчет Bandit в артефакты сборки
                    archiveArtifacts artifacts: 'bandit_report.json', allowEmptyArchive: true
                }
            }
        }
        stage('Test') {
            steps {
                echo 'Запуск тестов...'
                bat 'python -m pip install pytest || exit 0'
                bat 'python -m pytest test_backup.py'
            }
        }
        stage('Archive') {
            steps {
                echo 'Сохранение артефакта...'
                bat 'if not exist artifacts mkdir artifacts'
                bat 'echo Build %BUILD_NUMBER% > artifacts\\build.txt'
                // Добавим отчет bandit и сюда, чтобы он точно попал в артефакты сборки
                bat 'if exist bandit_report.json copy bandit_report.json artifacts\\bandit_report.json'
                archiveArtifacts artifacts: 'artifacts/**', allowEmptyArchive: true
            }
        }
    }
    post {
        always {
            echo "Pipeline завершён. Номер сборки: ${env.BUILD_NUMBER}"
        }
        success {
            echo 'Все этапы прошли успешно!'
        }
        failure {
            echo 'Один из этапов завершился с ошибкой'
        }
    }
}