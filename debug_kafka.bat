@echo off
echo ==================================================
echo 1. Checking All Containers (including stopped ones)...
echo ==================================================
docker ps -a

echo.
echo ==================================================
echo 2. Kafka Container Logs (Last 50 lines)...
echo ==================================================
docker logs csehackathon-kafka-1 --tail 50

echo.
echo ==================================================
echo 3. Attempting to start Kafka explicitly...
echo ==================================================
docker start csehackathon-kafka-1
timeout /t 5
docker ps

pause
