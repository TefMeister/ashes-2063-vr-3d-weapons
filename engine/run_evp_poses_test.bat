@echo off
rem run_evp_poses_test.bat -- compile and run engine\evp_poses_test.cpp against the shipped evp_poses.h (no game needed).
if exist "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if exist "D:\VSBuildTools\VC\Auxiliary\Build\vcvars64.bat" call "D:\VSBuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if not exist "%TEMP%\ashes_evpo_test" mkdir "%TEMP%\ashes_evpo_test"
cl /nologo /EHsc /W3 /std:c++17 /Fo"%TEMP%\ashes_evpo_test\\" /Fe"%TEMP%\ashes_evpo_test\evp_poses_test.exe" "%~dp0evp_poses_test.cpp"
if errorlevel 1 exit /b 1
"%TEMP%\ashes_evpo_test\evp_poses_test.exe" %*
