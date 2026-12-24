@echo off
rem evp_start.bat -- ONE double click (the Desktop icon "Ashes EVP test"): Ashes on the pretend headset with both hands on a gun,
rem and Enhanced VR Presence open on it. Everything is in pose_session.py.
title Ashes EVP test: pick a gun here
cd /d "%~dp0"
python pose_session.py
if errorlevel 1 pause
