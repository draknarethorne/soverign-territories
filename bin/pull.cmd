@echo off
call "%~dp0_env.cmd"
set "HERE=%~dp0"
rem No arguments mirrors custom zz_ folders from every installed active workspace.
%PY% tools\workflows\comfy_workflows.py pull --apply %*
call "%HERE%_end.cmd" %errorlevel%
