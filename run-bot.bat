@echo off
setlocal

pushd "%~dp0"
py "src\discord_spam_detector\bot.py"
set "exit_code=%errorlevel%"
popd

if not "%exit_code%"=="0" (
    echo Bot stopped with an error.
    pause
)

exit /b %exit_code%