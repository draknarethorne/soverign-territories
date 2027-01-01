@echo off
call "%~dp0_env.cmd"
set "HERE=%~dp0"
if "%~1"=="" (
  echo Usage: deploy HERO [STAGE] [options]    e.g. deploy Draknara scene --dry-run
  echo        deploy [options]                 e.g. deploy --group sovereign-females --stage motion --dry-run
  echo        deploy --all -w "WS" [--dry-run] whole workspace: home sets, templates, missing customs; preserves local custom edits
  echo        deploy --version V3 --group G -w "WS" [--dry-run]   the V3 candidate beside its V2 twins; differing files kept unless --mode rebuild
  echo Copies workflows from the repo to their home workspace^(s^); an existing workflow only gets its prompt values updated.
  echo Within its filters it also moves misplaced workflows to their standard folder and backs up, then removes,
  echo   generated-named workflows no source defines any more ^(never root-level, _custom or zz_ files^).
  echo Options pass through: --group G, -w "WS" ^(a workspace that accepts the set^), --include custom^|staged, --templates,
  echo   --mode new^|existing, --match TEXT, --dry-run ^(preview^). Backups: ^<install^>\.sovereign\workflow-backups, older than 7 days pruned.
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
if /i "%ARG%"=="studio" (set "ARGS=%ARGS% --stage studio") else (set "ARGS=%ARGS% --stage %1")
shift
:collect
if "%~1"=="" goto run
set "ARGS=%ARGS% %1"
shift
goto collect
:run
%PY% tools\workflows\comfy_workflows.py deploy --apply %ARGS%
call "%HERE%_end.cmd" %errorlevel%
