@echo off
call "%~dp0_env.cmd"
if "%~1"=="" (
  echo Usage: animate HERO [--dry-run]    e.g. animate Drakness
  echo Video prompts from data\animation cards, then MiniMax workflows tracked in git, then deploy to the hero's home workspace.
  call "%~dp0_end.cmd" 1
  exit /b 1
)
set "EXTRA=%~2"
if "%~2"=="" set "EXTRA=%~3"
if "%~2"=="--dry-run" set "EXTRA=--dry-run"
echo == video prompts
if /i "%EXTRA%"=="--dry-run" (
  %PY% tools\generators\gen_animation.py --dry-run
) else (
  %PY% tools\generators\gen_animation.py
)
if errorlevel 1 (
  call "%~dp0_end.cmd" 1
  exit /b 1
)
if /i "%EXTRA%"=="--dry-run" echo    Preview only: the workflow steps below compare against prompts already on disk.
echo == video workflows
%PY% tools\workflows\comfy_workflows.py make --apply --engine minimax --create --hero %~1 %EXTRA%
echo == deploy to the home workspace
%PY% tools\workflows\comfy_workflows.py deploy --apply --engine minimax --hero %~1 %EXTRA%
call "%~dp0_end.cmd" %errorlevel%
