@echo off
call "%~dp0_env.cmd"
set "HERE=%~dp0"
rem ST Upgrade from the command line: -w "WS" [FOLDER ...] [--version V3]; previews unless --apply, which backs each file up first.
%PY% tools\workflows\v2_workflows.py upgrade %*
call "%HERE%_end.cmd" %errorlevel%
