@echo off
rem intake-preflight  read-only seconds-long check of a staged intake folder before a long Universe rebase:
rem same bytes or same photo ID under different people (run stops), images preparation refuses (run holds them).
call "%~dp0_env.cmd"
%PY% tools\art\likeness_library\intake_preflight.py %*
call "%~dp0_end.cmd" %errorlevel%
