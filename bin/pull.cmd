@echo off
call "%~dp0_env.cmd"
set "HERE=%~dp0"
rem No arguments mirrors the _custom folder of every installed active workspace.
%PY% tools\workflows\comfy_workflows.py pull --apply %*
call "%HERE%_end.cmd" %errorlevel%
