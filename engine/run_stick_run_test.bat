@echo off
rem run_stick_run_test.bat -- compile and run engine\stick_run_test.cpp against the shipped stick_run.h (no game needed).
if exist "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if exist "D:\VSBuildTools\VC\Auxiliary\Build\vcvars64.bat" call "D:\VSBuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if not exist "%TEMP%\ashes_stickrun_test" mkdir "%TEMP%\ashes_stickrun_test"
cl /nologo /EHsc /W3 /std:c++17 /Fo"%TEMP%\ashes_stickrun_test\\" /Fe"%TEMP%\ashes_stickrun_test\stick_run_test.exe" "%~dp0stick_run_test.cpp"
if errorlevel 1 exit /b 1
"%TEMP%\ashes_stickrun_test\stick_run_test.exe" %*
