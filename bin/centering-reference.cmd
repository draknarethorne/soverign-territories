@echo off
rem Fixed likeness centering reference. Preview by default; --write creates a NEW version file, never overwrites.
call "%~dp0_env.cmd"
%PY% tools\art\likeness_library\centering_reference.py %*
set "RC=%errorlevel%"
call "%~dp0_end.cmd" %RC%
exit /b %RC%
