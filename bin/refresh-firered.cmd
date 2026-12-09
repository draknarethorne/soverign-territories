@echo off
call "%~dp0_env.cmd"
if "%~1"=="" (
  echo Usage: refresh-firered HERO [STAGE] [--dry-run]    e.g. refresh-firered Draknora scene
  echo The same loop for FireRed: prompts, then FireRed workflows in workflows\SET\HERO next to the Qwen ones, then deploy to the home workspace.
  call "%~dp0_end.cmd" 1
  exit /b 1
)
set "STAGE="
set "EXTRA=%~3"
if not "%~2"=="" (
  if "%~2"=="--dry-run" (set "EXTRA=--dry-run") else (if "%~2"=="studio" (set "STAGE=--class studio") else (set "STAGE=--stage %~2"))
)
call "%~dp0_slug.cmd" "%~1"
echo == prompts
if /i "%EXTRA%"=="--dry-run" (
  %PY% tools\generators\gen_prompt.py --slug %SLUG% --dry-run
) else (
  %PY% tools\generators\gen_prompt.py --slug %SLUG% >nul
)
if errorlevel 1 (
  call "%~dp0_end.cmd" 1
  exit /b 1
)
if /i "%EXTRA%"=="--dry-run" echo    Preview only: the workflow steps below compare against prompts already on disk.
echo == FireRed workflows
%PY% tools\workflows\comfy_workflows.py make --apply --engine firered --create --hero %~1 %STAGE% %EXTRA%
echo == deploy to the home workspace
%PY% tools\workflows\comfy_workflows.py deploy --apply --engine firered --hero %~1 %STAGE% %EXTRA%
call "%~dp0_end.cmd" %errorlevel%
