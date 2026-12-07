@echo off
call "%~dp0_env.cmd"
rem todo            write docs\todo.md: the open work of the active plans
rem todo --print    show it instead of writing
%PY% tools\art\todo_report.py %*
call "%~dp0_end.cmd" %errorlevel%
