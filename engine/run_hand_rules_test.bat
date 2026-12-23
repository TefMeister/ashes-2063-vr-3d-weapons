@echo off
rem run_hand_rules_test.bat -- compile and run engine\hand_rules_test.cpp against the shipped hand_rules.h (no game needed).
if exist "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if exist "D:\VSBuildTools\VC\Auxiliary\Build\vcvars64.bat" call "D:\VSBuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if not exist "%TEMP%\ashes_handrules_test" mkdir "%TEMP%\ashes_handrules_test"
cl /nologo /EHsc /W3 /std:c++17 /Fo"%TEMP%\ashes_handrules_test\\" /Fe"%TEMP%\ashes_handrules_test\hand_rules_test.exe" "%~dp0hand_rules_test.cpp"
if errorlevel 1 exit /b 1
"%TEMP%\ashes_handrules_test\hand_rules_test.exe" %*
