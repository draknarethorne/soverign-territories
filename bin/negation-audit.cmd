@echo off
call "%~dp0_env.cmd"
rem negation-audit            report heuristic phrase matches for contextual review; advisory only
rem negation-audit --review   also list generic no/not/nothing/without matches
%PY% tools\art\negation_audit.py %*
call "%~dp0_end.cmd" %errorlevel%
