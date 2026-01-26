@echo off
echo ==================================================
echo 1. Pulling Zookeeper (This may take time)...
echo ==================================================
docker pull confluentinc/cp-zookeeper:7.4.0
if %errorlevel% neq 0 (
    echo [ERROR] Failed to pull Zookeeper. Check your internet connection.
    pause
    exit /b %errorlevel%
)

echo ==================================================
echo 2. Pulling Kafka (This may take time)...
echo ==================================================
docker pull confluentinc/cp-kafka:7.4.0
if %errorlevel% neq 0 (
    echo [ERROR] Failed to pull Kafka. Check your internet connection.
    pause
    exit /b %errorlevel%
)

echo ==================================================
echo 3. Starting Services...
echo ==================================================
docker-compose up -d
timeout /t 10

echo ==================================================
echo 4. Running Status Check...
echo ==================================================
docker ps

echo ==================================================
echo 5. Running Verification Script...
echo ==================================================
python verify_setup.py
pause
