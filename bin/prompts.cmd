@echo off
call "%~dp0_env.cmd"
%PY% tools\generators\generate_prompts.py %*
call "%~dp0_end.cmd" %errorlevel%
