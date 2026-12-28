@echo off
call "%~dp0_env.cmd"
set "HERE=%~dp0"
rem Previews unless --apply; --apply needs the workspace running with a browser open on it (ST Batch panel).
%PY% tools\workflows\batch_queue.py %*
call "%HERE%_end.cmd" %errorlevel%
