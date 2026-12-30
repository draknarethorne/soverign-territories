@echo off
rem rebase-recap SIMPLE-RECEIPT.json; previews by default, --apply writes only recap/audit reports (legacy RUN-DIR retired).
call "%~dp0_env.cmd"
%PY% tools\art\likeness_library\rebase_recap.py %*
call "%~dp0_end.cmd" %errorlevel%
