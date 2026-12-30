@echo off
rem universe-retire  keep a superseded Universe's run receipts (hash-verified, never overwritten) then delete it.
rem Preview by default; --apply retires; --check re-hashes kept receipts.
call "%~dp0_env.cmd"
%PY% tools\art\likeness_library\universe_retire.py %*
set "RC=%errorlevel%"
call "%~dp0_end.cmd" %RC%
exit /b %RC%
