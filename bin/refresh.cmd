@echo off
call "%~dp0_env.cmd"
%PY% tools\workflows\refresh.py %*
call "%~dp0_end.cmd" %errorlevel%
