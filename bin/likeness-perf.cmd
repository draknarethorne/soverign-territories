@echo off
rem likeness-perf  comparable timing runs in a NEW disposable Universe (preview by default; run --apply executes),
rem plus read-only step-time and output-parity reports between runs of the same input.
call "%~dp0_env.cmd"
%PY% tools\art\likeness_library\perf_run.py %*
set "RC=%errorlevel%"
call "%~dp0_end.cmd" %RC%
exit /b %RC%
