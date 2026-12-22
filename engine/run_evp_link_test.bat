@echo off
rem run_evp_link_test.bat -- compile and run engine\evp_link_test.cpp against the shipped evp_link.h (no game needed).
if exist "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if exist "D:\VSBuildTools\VC\Auxiliary\Build\vcvars64.bat" call "D:\VSBuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if not exist "%TEMP%\ashes_evp_test" mkdir "%TEMP%\ashes_evp_test"
cl /nologo /EHsc /W3 /std:c++17 /Fo"%TEMP%\ashes_evp_test\\" /Fe"%TEMP%\ashes_evp_test\evp_link_test.exe" "%~dp0evp_link_test.cpp"
if errorlevel 1 exit /b 1
"%TEMP%\ashes_evp_test\evp_link_test.exe" %*
