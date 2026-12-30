@echo off
call "%~dp0_env.cmd"
rem prune-backups          preview: old workspace-local workflow backup runs to delete (keeps 7 days and each newest run);  prune-backups --apply deletes them
%PY% tools\workflows\prune_backups.py %*
call "%~dp0_end.cmd" %errorlevel%
