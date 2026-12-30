@echo off
call "%~dp0_env.cmd"
set "HERE=%~dp0"
rem Previews unless --apply; default workspaces are those with "v2": true in workflows\workspaces.json.
%PY% tools\workflows\comfy_workflows.py nodes %*
call "%HERE%_end.cmd" %errorlevel%
