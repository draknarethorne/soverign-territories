@echo off
rem Clean Universe creation only; preview by default.
call "%~dp0_env.cmd"
%PY% -m tools.art.universe_creation %*
set "RC=%errorlevel%"
call "%~dp0_end.cmd" %RC%
exit /b %RC%
