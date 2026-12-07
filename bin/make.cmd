@echo off
call "%~dp0_env.cmd"
set "HERE=%~dp0"
if "%~1"=="" (
  echo Usage: make HERO [STAGE] [options]    e.g. make Draknara scene --dry-run
  echo        make [options]                 e.g. make --group sovereign-females --match Motion --dry-run
  echo Creates or refreshes repo workflows from the prompts ^(repo only; deploy is separate^). Options pass through: --group G, --match TEXT, --dry-run.
  call "%HERE%_end.cmd" 1
  exit /b 1
)
set "ARGS="
set "ARG=%~1"
if "%ARG:~0,1%"=="-" goto collect
set "ARGS=--hero %1"
shift
set "ARG=%~1"
if "%ARG%"=="" goto run
if "%ARG:~0,1%"=="-" goto collect
if /i "%ARG%"=="studio" (set "ARGS=%ARGS% --class studio") else (set "ARGS=%ARGS% --stage %1")
shift
:collect
if "%~1"=="" goto run
set "ARGS=%ARGS% %1"
shift
goto collect
:run
%PY% tools\workflows\comfy_workflows.py make --apply --create %ARGS%
call "%HERE%_end.cmd" %errorlevel%
