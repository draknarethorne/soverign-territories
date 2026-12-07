@echo off
call "%~dp0_env.cmd"
set "HERE=%~dp0"
if "%~1"=="" (
  echo Usage: pull HERO [STAGE] [options]    keeps what you made or edited in the hero's home workspace: new workflows become curated, edits to curated ones and zz_Shots are captured in the repo
  echo        pull [options]                 e.g. pull --only templates --dry-run
  echo Options pass through: --only shots^|templates, -w "WS", --prune, --force, --dry-run ^(preview^).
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
%PY% tools\workflows\comfy_workflows.py pull --apply %ARGS%
call "%HERE%_end.cmd" %errorlevel%
