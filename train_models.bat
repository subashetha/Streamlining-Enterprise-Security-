@echo off
REM Step-by-step ML Training Setup
REM Run this to train models with existing data

echo ========================================
echo ML Model Training - Step by Step
echo ========================================

echo.
echo Step 1: Re-splitting existing data with correct naming...
python dataset_generation\split_data.py --input-dir data\raw --output-dir data\processed

if errorlevel 1 (
    echo ERROR: Data splitting failed!
    pause
    exit /b 1
)

echo.
echo Step 2: Training Firewall Model...
python ml_models\train_model.py --data-type firewall --train-file data\processed\firewall_logs_train.csv --test-file data\processed\firewall_logs_test.csv --model-dir ml_models\saved_models

if errorlevel 1 (
    echo ERROR: Firewall model training failed!
    pause
    exit /b 1
)

echo.
echo Step 3: Training Network Model...
python ml_models\train_model.py --data-type network --train-file data\processed\network_traffic_train.csv --test-file data\processed\network_traffic_test.csv --model-dir ml_models\saved_models

if errorlevel 1 (
    echo ERROR: Network model training failed!
    pause
    exit /b 1
)

echo.
echo Step 4: Training Tickets Model...
python ml_models\train_model.py --data-type tickets --train-file data\processed\system_tickets_train.csv --test-file data\processed\system_tickets_test.csv --model-dir ml_models\saved_models

if errorlevel 1 (
    echo ERROR: Tickets model training failed!
    pause
    exit /b 1
)

echo.
echo Step 5: Testing Models...
python test_ml_inference.py

echo.
echo ========================================
echo ALL MODELS TRAINED SUCCESSFULLY!
echo ========================================
echo.
echo Models saved in: ml_models\saved_models\
echo   - firewall\
echo   - network\
echo   - tickets\
echo.

pause
