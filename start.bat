@echo off
title Project Nexus - Dev Server
cd /d "%~dp0"
echo Starting Project Nexus (Backend + Frontend)...
call npm.cmd run dev
pause
