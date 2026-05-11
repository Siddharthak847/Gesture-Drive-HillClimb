@echo off
title Gesture Drive Pro - Launcher
:menu
cls
echo ========================================
echo        GESTURE DRIVE PRO LAUNCHER
echo ========================================
echo [1] Start Controller
echo [2] Configure Gestures (Settings)
echo [3] Exit
echo ========================================
set /p choice="Enter choice (1-3): "

if "%choice%"=="1" goto start
if "%choice%"=="2" goto config
if "%choice%"=="3" exit
goto menu

:start
echo Starting Controller...
py HillClimbController.py
pause
goto menu

:config
echo Opening Settings...
py ConfigUI.py
goto menu
