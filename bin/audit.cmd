@echo off
call "%~dp0_env.cmd"
set "HERE=%~dp0"
set "NAME=%~1"
if "%NAME%"=="" goto usage
set "REST="
shift
:collect
if "%~1"=="" goto run
set "REST=%REST% %1"
shift
goto collect
:run
if /i "%NAME%"=="identity" %PY% tools\art\identity_audit.py%REST% & goto done
if /i "%NAME%"=="negation" %PY% tools\art\negation_audit.py%REST% & goto done
if /i "%NAME%"=="library"  %PY% tools\art\library_audit.py%REST% & goto done
if /i "%NAME%"=="style"    %PY% tools\art\style_audit.py%REST% & goto done
if /i "%NAME%"=="codex"    %PY% tools\art\audits\codex_drift.py%REST% & goto done
if /i "%NAME%"=="prefix"   %PY% tools\workflows\prefix_audit.py%REST% & goto done
if /i "%NAME%"=="all" goto all
echo Unknown audit '%NAME%'.
:usage
echo Usage: audit NAME [options]
echo    identity   every angel, sister and bound hero: colours defined and in the Prime prompt, build in the Bare prompt, no bulky wording on women   ^(--check fails on a problem^)
echo    negation   heuristic phrase matches in positive prompts for contextual review   ^(--review; advisory only^)
echo    library    thin library folders that many cards lean on, and pieces no card uses   ^(--scope S^)
echo    style      wording and style checks across the art data
echo    codex      the roster pages in docs\codex\heroes against the cards and identity JSON   ^(--check^)
echo    prefix     every workflow in a ComfyUI install: output path from the installed prefix node against the repository one, shared folders, renames, AT30 short names   ^(-w WORKSPACE [--compare OLD.json]; report under tmp\prefix-audit^)
echo    all        identity and codex checks plus an advisory negation report
call "%HERE%_end.cmd" 1
exit /b 1
:all
%PY% tools\art\identity_audit.py --check
if errorlevel 1 goto done
%PY% tools\art\negation_audit.py --no-sources
if errorlevel 1 goto done
%PY% tools\art\audits\codex_drift.py --check
:done
call "%HERE%_end.cmd" %errorlevel%
