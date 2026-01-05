@echo off
echo ==========================================
echo       Uploading to GitHub...
echo       Target: https://github.com/1141RWD/3B332042/
echo ==========================================
echo.

echo 0. Configuring Remote...
if not exist .git (
    echo Initializing Git repository...
    git init
    git branch -M main
)
git remote set-url origin https://github.com/1141RWD/3B332042.git || git remote add origin https://github.com/1141RWD/3B332042.git

echo 1. Adding files...
git add .

echo 2. Committing changes...
git commit -m "Auto update: %date% %time%"

echo 3. Pushing to GitHub...
git push origin main

echo.
echo ==========================================
if %errorlevel% equ 0 (
    echo       Upload Success!
) else (
    echo       Upload Failed. Please check internet or login.
)
echo ==========================================
pause
