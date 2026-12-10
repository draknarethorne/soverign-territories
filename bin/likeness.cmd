@echo off
rem General library only; Artists use likeness-artists.cmd with the same engine.
rem likeness    compare faces in the photo library; retire or archive people   (diagnostics | audit-core | compare A B | folder NAME | like FILE | retire NAME | archive-list FILE | promote PROSPECT HERO | undo)
rem             moving commands preview until you add --apply; --sheet FILE.png saves a picture of the faces involved
rem             diagnostics is a standalone report utility
call "%~dp0_env.cmd"
%PY% tools\art\likeness.py %*
call "%~dp0_end.cmd" %errorlevel%
