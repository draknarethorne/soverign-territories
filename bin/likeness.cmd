@echo off
rem General library read-only tools plus cast transfer; Artists use artists-gallery.cmd.
rem likeness    compare faces in the photo library   (scan | audit-core | calibrate | diagnostics | policy | compare A B | like FILE | transfer --promote P --to SLOT | index | profile NAME | who)
rem             transfer and index --import preview until you add --apply; --sheet FILE.png saves a picture of the faces involved
rem             person renames use Review (likeness-actions.cmd); diagnostics is a standalone report utility
call "%~dp0_env.cmd"
%PY% tools\art\likeness.py %*
call "%~dp0_end.cmd" %errorlevel%
