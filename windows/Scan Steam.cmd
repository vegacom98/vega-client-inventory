@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 2
if "%~1"=="" (
  echo Drag a steamapps folder onto this script to scan it.
  pause
  popd
  exit /b 2
)
set "id=desk-%RANDOM%-%RANDOM%"
echo Writing %id%.json in the application folder.
"vega-inventory.exe" --station "%id%" --output "%id%.json" "%~f1"
set "result=%errorlevel%"
echo.
pause
popd
exit /b %result%
