@echo off
rem Normal intake previews by default; named measurement, binding and publication have explicit modes.
call "%~dp0_env.cmd"
set "MODE=preview"
for %%A in (%*) do (
  if /i "%%~A"=="--apply" set "MODE=apply"
  if /i "%%~A"=="--dry-run" set "MODE=preview"
  if /i "%%~A"=="--check" set "MODE=check"
  if /i "%%~A"=="--undo" set "MODE=undo"
  if /i "%%~A"=="--named-recovery-preview" set "MODE=named-preview"
  if /i "%%~A"=="--named-recovery-measure-preview" set "MODE=named-preview"
  if /i "%%~A"=="--named-recovery-measure" set "MODE=named-measure"
  if /i "%%~A"=="--named-recovery-measure-resume" set "MODE=named-resume"
  if /i "%%~A"=="--named-recovery-measure-check" set "MODE=named-check"
  if /i "%%~A"=="--named-recovery-bind" set "MODE=named-bind"
  if /i "%%~A"=="--named-recovery-apply" set "MODE=named-apply"
  if /i "%%~A"=="--named-recovery-check" set "MODE=named-check"
  if /i "%%~A"=="--named-recovery-recover" set "MODE=named-recover"
  if /i "%%~A"=="--named-recovery-recover-apply" set "MODE=named-recover-apply"
)
if /i "%MODE%"=="preview" (
  %PY% tools\art\likeness_library\normal_import.py --dry-run %*
) else (
  %PY% tools\art\likeness_library\normal_import.py %*
)
set "RC=%errorlevel%"
call "%~dp0_end.cmd" %RC%
exit /b %RC%
