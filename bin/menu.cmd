@echo off
rem Double-click menu for the common operations. Each choice runs one of the scripts in this folder.
:menu
echo.
echo  Sovereign Territories
echo   1  Refresh a hero (prompts, workflows, deploy to her home workspace)
echo   2  Refresh a whole set (angel-primes, sovereign-dawn ...)
echo   3  Set up a workspace (deploy its sets, tidy, cleanup, status)
echo   SG Preview generic Female/Male scaffolding (no writes)
echo   SE Preview Edit recipe scaffolding (no writes)
echo   4  Publish a temporary copy to another workspace
echo   5  Clean up a workspace
echo   6  Status
echo   7  Workspaces
echo   8  Preview tests for changed work (HEAD; bin\validate.cmd --changed HEAD --check executes)
echo   Y  Isolated quick mutation validation (safe beside intake)
echo   Z  Routine commit checks (use bin\check.cmd --deep for explicit test hooks)
echo   0  Deep quality checks (explicit unit and mutation hooks; slower)
echo   9  Refresh FireRed for a hero
echo   A  Animate a hero (video prompts, workflows, deploy)
echo   L  Normal photo intake: bounded FULL/LEAN/FAST pipeline verified; current-library, fresh-baseline and human review remain gated
echo   LM Preview full-rebase manifest (source checks only; no reset, matching, or library writes)
echo   SB Preview clean Sandbox baseline (Production to Source to Working; no changes)
echo   VC Scan for exact Various arrivals or preview a reviewed cleanup plan (no changes)
echo   SR Preview SIMPLE whole-library rebase (can prepare/measure the full library)
echo   RR Preview saved SIMPLE recap/audit (reports only; no matching or moves)
echo   RE Preview recoverable retirement of folders emptied by an applied SIMPLE rebase (Sandbox; no moves)
echo   MH Sandbox movement history: see Help for ordered-release command (reports only)
echo   RD Check red-release snapshot evidence (read only; no release)
echo   R  Photo review gallery (read-only audit; history-only repair flags in Help)
echo   G  Preview gallery upkeep (rename, padded/head/chest; no matching or writes)
echo   GR Preview reports-only gallery refresh (no photo upkeep)
echo   P  Preview sandbox image preparation comparisons (no source or identity changes)
echo      P also offers COMPACT/COLLAGE history, mixed storage experiments or a complete rebase replay
echo   U  Preview same-mask eraser A/B (LaMa vs OpenCV; comparison only)
echo   V  Preview unconfirmed overlay reference candidates
echo   J  Preview early Junk quarantine from a completed preparation report (no moves)
echo   T  Preview artist-only likeness grouping in the sandbox (shared engine, no moves)
echo   V  Preview separate Artist gallery pages (no matching or source changes)
echo   C  Photo library check (read only: anything waiting?)
echo   B  Back up the photo library and ComfyUI inputs
echo      B also offers lossless snapshot archives or a bounded format benchmark (Help lists apply/check)
echo   X  Intake-aware sandbox clean start (inventory or verify; completed-stage recovery flags in Help)
echo   LC Preview saved-input LEAN continuation (no reset, intake, matching or install)
echo   N  Preview sandbox run-retention decisions (read only)
echo   F  Preview reference-render batch (offline, no workflow deployment or queue)
echo   D  Refresh rendering selection/results gallery (reports only)
echo   O  Refresh the ComfyUI outputs browser (reports only; pull is separate)
echo   E  Compare frozen reference sources and renders (reports only)
echo   S  Style audit (which art wording leans illustrated)
echo   K  Backdrop wording check (read only: old cream studio wording left in the repo or a workspace?)
echo   H  Help (all scripts)
echo   Q  Quit
set "CH="
set /p "CH=Choice: "
if /i "%CH%"=="Q" exit /b 0
if /i "%CH%"=="SG" call "%~dp0scaffold-generic.cmd" & pause & goto menu
if /i "%CH%"=="SE" call "%~dp0scaffold-edit.cmd" --summary & pause & goto menu
if /i "%CH%"=="RR" goto simplerecap
if /i "%CH%"=="RE" goto retireempty
if /i "%CH%"=="MH" (
  echo Use movement-history.cmd in Help; supply all release IDs in order.
  pause
  goto menu
)
if /i "%CH%"=="RD" goto reddiagnostic
if /i "%CH%"=="H" call "%~dp0help.cmd" & pause & goto menu
if /i "%CH%"=="S" call "%~dp0audit.cmd" style & pause & goto menu
if /i "%CH%"=="K" call "%~dp0backdrop.cmd" --repo --workspaces --check & pause & goto menu
if /i "%CH%"=="L" goto normalintake
if /i "%CH%"=="LM" goto rebasemanifest
if /i "%CH%"=="SB" goto sandboxbaseline
if /i "%CH%"=="VC" goto variouscleanup
if /i "%CH%"=="SR" goto simplerebase
if /i "%CH%"=="R" call "%~dp0people-gallery-review.cmd" & pause & goto menu
if /i "%CH%"=="G" call "%~dp0people-gallery.cmd" --dry-run & pause & goto menu
if /i "%CH%"=="GR" call "%~dp0people-gallery.cmd" --reports-only --dry-run & pause & goto menu
if /i "%CH%"=="C" call "%~dp0library-check.cmd" & pause & goto menu
if /i "%CH%"=="B" goto backup
if /i "%CH%"=="X" goto sandboxrebase
if /i "%CH%"=="LC" goto leancontinue
if /i "%CH%"=="N" goto retention
if /i "%CH%"=="F" goto referencerender
if /i "%CH%"=="D" goto rendergallery
if /i "%CH%"=="O" goto outputsgallery
if /i "%CH%"=="E" goto referencecomparison
if /i "%CH%"=="P" goto preparation
if /i "%CH%"=="U" goto erasercompare
if /i "%CH%"=="V" goto overlayreview
if /i "%CH%"=="J" goto preparationjunk
if /i "%CH%"=="T" goto artistlikeness
if /i "%CH%"=="V" goto artistgallery
if "%CH%"=="2" goto group
if "%CH%"=="3" goto setup
if "%CH%"=="4" goto publish
if "%CH%"=="5" goto cleanup
if "%CH%"=="6" call "%~dp0status.cmd" & pause & goto menu
if "%CH%"=="7" call "%~dp0workspaces.cmd" & pause & goto menu
if "%CH%"=="8" call "%~dp0validate.cmd" --changed HEAD --dry-run & pause & goto menu
if /i "%CH%"=="Y" call "%~dp0validate.cmd" --isolated --quick & pause & goto menu
if /i "%CH%"=="Z" call "%~dp0check.cmd" & pause & goto menu
if "%CH%"=="0" call "%~dp0check.cmd" --deep & pause & goto menu
set "SCRIPT="
if "%CH%"=="1" set "SCRIPT=refresh.cmd"
if "%CH%"=="9" set "SCRIPT=refresh-firered.cmd"
if /i "%CH%"=="A" set "SCRIPT=animate.cmd"
if not defined SCRIPT goto menu
set "HERO="
set "STG="
set /p "HERO=Hero (for example Draknara): "
set /p "STG=Stage (poses, head, scene, hair, motion, armor, clothing, studio; blank for all): "
set "DRY="
set /p "DRY=Dry run first? (y/n): "
set "FLAG="
if /i "%DRY%"=="y" set "FLAG=--dry-run"
if "%STG%"=="" (
  call "%~dp0%SCRIPT%" "%HERO%" "" %FLAG%
) else (
  call "%~dp0%SCRIPT%" "%HERO%" "%STG%" %FLAG%
)
pause
goto menu
:referencerender
set "ROOT="
set "BATCH="
set /p "ROOT=Library absolute path: "
set /p "BATCH=Render request JSON absolute path: "
call "%~dp0render-reference.cmd" preview "%BATCH%" --root "%ROOT%" --dry-run
pause
goto menu
:rendergallery
set "ROOT="
set /p "ROOT=Library absolute path: "
call "%~dp0render-gallery.cmd" --root "%ROOT%" --apply
pause
goto menu
:outputsgallery
set "ROOT="
set /p "ROOT=Library absolute path: "
call "%~dp0render-reference.cmd" outputs --root "%ROOT%" --apply
pause
goto menu
:referencecomparison
set "ROOT="
set "BATCH="
set /p "ROOT=Library absolute path: "
set /p "BATCH=Frozen reference batch ID: "
call "%~dp0render-reference.cmd" compare "%BATCH%" --root "%ROOT%" --dry-run
if errorlevel 1 (
  pause
  goto menu
)
set "APPLY="
set /p "APPLY=Publish comparison page? (y/n): "
if /i "%APPLY%"=="y" call "%~dp0render-reference.cmd" compare "%BATCH%" --root "%ROOT%" --apply
pause
goto menu
:normalintake
set "PROFILE=lean"
set "SELECT="
set /p "PROFILE=Profile (full/lean/fast; Enter for lean): "
if "%PROFILE%"=="" set "PROFILE=lean"
set /p "SELECT=Various arrival scope (enter --photo-id ID for each; blank previews all pending): "
call "%~dp0library-preview.cmd" --profile "%PROFILE%" %SELECT%
if errorlevel 1 (
  pause
  goto menu
)
set "APPLY="
set /p "APPLY=Apply this preview? (y/n): "
if /i "%APPLY%"=="y" call "%~dp0library.cmd" --profile "%PROFILE%" --apply %SELECT%
pause
goto menu
:sandboxbaseline
call "%~dp0sandbox-baseline.cmd" --root "B:\Sovereign Territories Sandbox\Working" --dry-run
pause
goto menu
:variouscleanup
set "VCROOT="
set "VCPLAN="
set "VCSHA="
set /p "VCROOT=Absolute library path (blank cancels): "
if "%VCROOT%"=="" goto menu
set /p "VCPLAN=Absolute cleanup plan JSON path (blank scans for exact arrivals): "
if "%VCPLAN%"=="" (
  call "%~dp0various-cleanup.cmd" --root "%VCROOT%" --scan-exact
  pause
  goto menu
)
set /p "VCSHA=Cleanup plan SHA-256 (blank cancels): "
if "%VCSHA%"=="" goto menu
call "%~dp0various-cleanup.cmd" --root "%VCROOT%" --plan "%VCPLAN%" --sha256 "%VCSHA%" --dry-run
pause
goto menu
:simplerecap
set "RECEIPT="
set /p "RECEIPT=Saved SIMPLE receipt JSON absolute path (blank cancels): "
if "%RECEIPT%"=="" goto menu
call "%~dp0rebase-recap.cmd" "%RECEIPT%" --dry-run
if errorlevel 1 (
  pause
  goto menu
)
set "APPLY="
set /p "APPLY=Write recap/audit reports only? (y/n): "
if /i "%APPLY%"=="y" call "%~dp0rebase-recap.cmd" "%RECEIPT%" --apply
pause
goto menu
:retireempty
set "RERECEIPT="
set "RERUN="
set /p "RERECEIPT=Applied SIMPLE receipt (Working-relative or absolute; blank cancels): "
if "%RERECEIPT%"=="" goto menu
set /p "RERUN=New retirement run-id (letters/numbers/dash/underscore; blank cancels): "
if "%RERUN%"=="" goto menu
call "%~dp0retire-empty.cmd" --root "B:\Sovereign Territories Sandbox\Working" --receipt "%RERECEIPT%" --run-id "%RERUN%" --dry-run
if errorlevel 1 (
  pause
  goto menu
)
set "APPLY="
set /p "APPLY=Apply this saved retirement preview? (y/n): "
if /i "%APPLY%"=="y" call "%~dp0retire-empty.cmd" --root "B:\Sovereign Territories Sandbox\Working" --receipt "%RERECEIPT%" --run-id "%RERUN%" --apply
pause
goto menu
:simplerebase
set "SIMPLERUN="
set /p "SIMPLERUN=New SIMPLE run-id (preview may prepare all photos; blank cancels): "
if "%SIMPLERUN%"=="" goto menu
call "%~dp0normal-rebase.cmd" --root "B:\Sovereign Territories Sandbox\Working" --profile lean --run-id "%SIMPLERUN%" --dry-run
pause
goto menu
:reddiagnostic
set "RDROOT="
set "RDRECEIPT="
set "RDREPORT="
set "RDCACHE="
set /p "RDROOT=Absolute Sandbox Working root (blank cancels): "
if "%RDROOT%"=="" goto menu
set /p "RDRECEIPT=Applied SIMPLE receipt path (blank cancels): "
if "%RDRECEIPT%"=="" goto menu
set /p "RDREPORT=Checked snapshot HTML path (blank cancels): "
if "%RDREPORT%"=="" goto menu
set /p "RDCACHE=Saved general-domain cache path (blank cancels): "
if "%RDCACHE%"=="" goto menu
call "%~dp0red-release-diagnostic.cmd" --root "%RDROOT%" --receipt "%RDRECEIPT%" --report "%RDREPORT%" --cache "%RDCACHE%" --check
pause
goto menu
:rebasemanifest
set "MANIFESTRUN="
set /p "MANIFESTRUN=New manifest report run-id (letters/numbers/dot/dash/underscore): "
if "%MANIFESTRUN%"=="" goto menu
call "%~dp0rebase-manifest.cmd" --run-id "%MANIFESTRUN%" --dry-run
pause
goto menu
:preparation
set "PREPARATION=prepare"
set /p "PREPARATION=Preview prepare/history/experiment/replay (Enter keeps prepare): "
if /i "%PREPARATION%"=="history" goto preparationhistory
if /i "%PREPARATION%"=="experiment" goto storageexperiment
if /i "%PREPARATION%"=="replay" goto rebasepreview
set "ROOT="
set "RUN="
set /p "ROOT=Sandbox Working absolute path: "
set /p "RUN=Comparison run absolute path inside Working\_reports\preparation: "
set "STORAGE="
set /p "STORAGE=Evidence storage (full/lean; Enter resumes saved mode or starts lean): "
if "%STORAGE%"=="" (
  call "%~dp0prepare-images.cmd" --root "%ROOT%" --out "%RUN%" --dry-run
) else (
  call "%~dp0prepare-images.cmd" --root "%ROOT%" --out "%RUN%" --storage-mode "%STORAGE%" --dry-run
)
pause
goto menu
:preparationhistory
set "ROOT="
set "REPORT="
set "RUN="
set "STORAGE=compact"
set /p "ROOT=Sandbox Working absolute path: "
set /p "REPORT=Existing FULL or LEAN preparation report absolute path: "
set /p "RUN=New output directly inside Working\_reports\preparation-history: "
set /p "STORAGE=History mode compact/collage (Enter keeps compact): "
call "%~dp0preparation-history.cmd" --root "%ROOT%" --report "%REPORT%" --out "%RUN%" --mode "%STORAGE%" --dry-run
pause
goto menu
:rebasepreview
call "%~dp0rebase-replay.cmd" --dry-run
pause
goto menu
:storageexperiment
set "ROOT="
set "RUN="
set /p "ROOT=Read-only source library Working absolute path: "
set /p "RUN=NEW experiment output absolute path strictly under repository tmp: "
call "%~dp0storage-experiment.cmd" --root "%ROOT%" --out "%RUN%" --dry-run
pause
goto menu
:erasercompare
set "REPORT="
set "SOURCES="
set "RUN="
set /p "REPORT=Existing preparation run absolute path: "
set /p "SOURCES=Sources JSON list absolute path: "
set /p "RUN=New run absolute path inside Working\_reports\eraser-compare: "
call "%~dp0eraser-compare.cmd" --report "%REPORT%" --sources "%SOURCES%" --out "%RUN%" --dry-run
pause
goto menu
:overlayreview
set "REPORT="
set "SOURCES="
set "RUN="
set /p "REPORT=Existing preparation report absolute path: "
set /p "SOURCES=Source-list JSON absolute path: "
set /p "RUN=New run absolute path inside Working\_reports\eraser-compare: "
call "%~dp0overlay-review.cmd" --report "%REPORT%" --sources "%SOURCES%" --out "%RUN%" --dry-run
goto menu

:preparationjunk
set "ROOT="
set "RUN="
set /p "ROOT=Sandbox Working absolute path: "
set /p "RUN=Existing preparation run absolute path: "
call "%~dp0prepare-images.cmd" --root "%ROOT%" --out "%RUN%" --quarantine-junk --dry-run
pause
goto menu
:artistlikeness
set "ROOT="
set /p "ROOT=Sandbox Working absolute path: "
call "%~dp0likeness-artists.cmd" --root "%ROOT%" --dry-run group --singles
pause
goto menu
:artistgallery
set "ROOT="
set /p "ROOT=Sandbox Working absolute path: "
call "%~dp0artists-gallery.cmd" --root "%ROOT%" --dry-run
pause
goto menu
:sandboxrebase
set "ROOT="
set "RUN="
set /p "ROOT=Sandbox Working absolute path: "
set /p "RUN=New run directory inside Working (or existing run to verify): "
set "VERIFY="
set /p "VERIFY=Verify existing run only? (y/n): "
if /i "%VERIFY%"=="y" (
  call "%~dp0sandbox-rebase.cmd" "%ROOT%" "%RUN%" --check
  call "%~dp0rebase-recap.cmd" "%RUN%" --dry-run
) else (
  call "%~dp0sandbox-rebase.cmd" "%ROOT%" "%RUN%" --dry-run
)
echo Whole fresh rebase with live progress: bin\rebase-flow.cmd --root "%ROOT%" --run NAME --apply (preview without --apply)
echo Select --profile fast^|lean^|full; FAST is original-byte grouping/naming testing, not an implicit disposable mode.
echo Add --baseline working to preserve the installed baseline.
echo Explicit disposable sandbox/LEAN: add --recovery-mode disposable on every command; skips pre-intake derivatives/backup, reset-only recovery.
pause
goto menu
:retention
set "ROOT="
set /p "ROOT=Sandbox Working absolute path: "
call "%~dp0storage-retention.cmd" --root "%ROOT%" preview
pause
goto menu
:group
set "GRP="
set "DRY="
set /p "GRP=Set (angel-primes, sovereign-dawn, sovereign-territories, drakn-sisters): "
set /p "DRY=Dry run first? (y/n): "
set "FLAG="
if /i "%DRY%"=="y" set "FLAG=--dry-run"
call "%~dp0refresh-group.cmd" "%GRP%" %FLAG%
pause
goto menu
:setup
set "WS="
set "APPLY="
set /p "WS=Workspace (for example Angel Primes): "
set /p "APPLY=Apply (n = preview only)? (y/n): "
set "FLAG="
if /i "%APPLY%"=="y" set "FLAG=--apply"
call "%~dp0setup-workspace.cmd" "%WS%" %FLAG%
pause
goto menu
:publish
set "HERO="
set "WS="
set "DRY="
set /p "HERO=Hero (for example Drakness): "
set /p "WS=Workspace that accepts the set (for example Sovereign Territories): "
set /p "DRY=Dry run first? (y/n): "
set "FLAG="
if /i "%DRY%"=="y" set "FLAG=--dry-run"
call "%~dp0publish.cmd" "%HERO%" "%WS%" "" %FLAG%
pause
goto menu
:cleanup
set "WS="
set "APPLY="
set /p "WS=Workspace to clean up (for example Angel Primes): "
set /p "APPLY=Apply (n = preview only)? (y/n): "
set "FLAG="
if /i "%APPLY%"=="y" set "FLAG=--apply"
call "%~dp0cleanup.cmd" "%WS%" %FLAG%
pause
goto menu
:leancontinue
set "LCROOT="
set "LCSOURCE="
set "LCRUN="
set /p "LCROOT=Absolute sandbox Working path: "
set /p "LCSOURCE=Original completed LEAN run name: "
set /p "LCRUN=New continuation run name: "
call "%~dp0lean-continue.cmd" --root "%LCROOT%" --source-run "%LCSOURCE%" --run "%LCRUN%" --dry-run
pause
goto menu
:backup
set "RETIRECHECK="
set /p "RETIRECHECK=Check a synthetic Recycle Bin receipt? Full path (blank = backup/archive): "
if not "%RETIRECHECK%"=="" (
  call "%~dp0backup-retire.cmd" --check "%RETIRECHECK%"
  pause
  goto menu
)
set "ARCHIVE="
set /p "ARCHIVE=Preview lossless archive of an existing snapshot? Full path (blank = backup/benchmark): "
if not "%ARCHIVE%"=="" (
  set "ARCHIVEROOT="
  set /p "ARCHIVEROOT=Library root for durable large archives (blank = bounded tmp experiment): "
  set "ARCHIVEOUT="
  set /p "ARCHIVEOUT=New absolute output under repo tmp or selected library _backup\_packed: "
  call :archivepreview
  pause
  goto menu
)
set "SNAPSHOT="
set /p "SNAPSHOT=Benchmark an existing snapshot instead? Full snapshot path (blank = normal backup): "
if not "%SNAPSHOT%"=="" (
  call "%~dp0library-backup.cmd" --benchmark "%SNAPSHOT%" --dry-run
  pause
  goto menu
)
set "APPLY="
set "FLAG="
set /p "APPLY=Create the snapshot now? (n = preview only): "
if /i "%APPLY%"=="y" set "FLAG=--apply"
call "%~dp0library-backup.cmd" %FLAG%
pause
goto menu
:archivepreview
if not "%ARCHIVEROOT%"=="" (
  call "%~dp0backup-archive.cmd" "%ARCHIVE%" --library-root "%ARCHIVEROOT%" --out "%ARCHIVEOUT%" --dry-run
  exit /b
)
call "%~dp0backup-archive.cmd" "%ARCHIVE%" --out "%ARCHIVEOUT%" --dry-run
exit /b
