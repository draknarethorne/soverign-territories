@echo off
setlocal
call "%~dp0_env.cmd"
call "%~dp0_test-env.cmd"
if errorlevel 1 exit /b 1
rem Fast code tests for workflow tools, prompt generation and photo-library galleries.
%PY% -m unittest tools.art.likeness_utils.tests.test_diagnostics tools.art.likeness_utils.tests.test_diagnostics_routing
if errorlevel 1 (
  call "%~dp0_end.cmd" 1
  exit /b 1
)
%PY% tools\workflows\test_comfy_workflows.py
if errorlevel 1 (
  call "%~dp0_end.cmd" 1
  exit /b 1
)
%PY% tools\workflows\test_batch_queue.py
if errorlevel 1 (
  call "%~dp0_end.cmd" 1
  exit /b 1
)
%PY% tools\art\test_people_gallery.py
if errorlevel 1 (
  call "%~dp0_end.cmd" 1
  exit /b 1
)
%PY% tools\art\test_artists_gallery.py
if errorlevel 1 (
  call "%~dp0_end.cmd" 1
  exit /b 1
)
%PY% -m unittest tools.art.test_clean_preparation tools.art.test_retained_preparation tools.art.test_storage_retention tools.art.test_normal_finish
if errorlevel 1 (
  call "%~dp0_end.cmd" 1
  exit /b 1
)
%PY% -m unittest tools.art.likeness_library.tests.test_sandbox_reset tools.art.likeness_library.tests.test_rebase_recap tools.art.test_temporary_storage
if errorlevel 1 (
  call "%~dp0_end.cmd" 1
  exit /b 1
)
%PY% -m unittest tools.art.likeness_library.tests.test_review_gallery
if errorlevel 1 (
  call "%~dp0_end.cmd" 1
  exit /b 1
)
%PY% -m unittest tools.generators.test_gen_prompt_extends tools.generators.test_deluxe_reference tools.generators.test_source_naming tools.generators.test_base_sets
call "%~dp0_end.cmd" %errorlevel%
