@echo off
rem run_hand_holds_test.bat -- compile and run engine\hand_holds_test.cpp against the shipped hand_holds.h (no game needed).
if exist "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if exist "D:\VSBuildTools\VC\Auxiliary\Build\vcvars64.bat" call "D:\VSBuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if not exist "%TEMP%\ashes_hho_test" mkdir "%TEMP%\ashes_hho_test"
cl /nologo /EHsc /W3 /std:c++17 /Fo"%TEMP%\ashes_hho_test\\" /Fe"%TEMP%\ashes_hho_test\hand_holds_test.exe" "%~dp0hand_holds_test.cpp"
if errorlevel 1 exit /b 1
"%TEMP%\ashes_hho_test\hand_holds_test.exe" %*
