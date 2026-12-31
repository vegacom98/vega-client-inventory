@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 2
"vega-inventory.exe" --demo
set "result=%errorlevel%"
echo.
pause
popd
exit /b %result%
