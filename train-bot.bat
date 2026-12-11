@echo off
setlocal

pushd "%~dp0"

echo Choose a model training option:
choice /c 12 /n /m "Press 1 to train from the dataset, or 2 to retrain using moderator feedback: "
if errorlevel 2 goto retrain
if errorlevel 1 goto train

echo Invalid selection.
goto failure

:train
echo.
echo Training model from the dataset...
py "src\discord_spam_detector\train.py"
if errorlevel 1 goto failure
echo.
echo Model trained successfully.
goto success

:retrain
echo.
echo Retraining model with moderator feedback...
py "src\discord_spam_detector\retrain.py"
if errorlevel 1 goto failure

echo.
echo Activating the new model...
py "src\discord_spam_detector\update_model.py"
if errorlevel 1 goto failure
echo.
echo Model retrained and activated successfully.
goto success

:failure
echo.
echo Training failed. Check the output above for details.
popd
pause
exit /b 1

:success
popd
pause
