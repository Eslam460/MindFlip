@echo off
chcp 65001 >nul
title محلل الملفات المقررة في Windows - Windows Read-Only File Analyzer

echo.
echo ========================================
echo    محلل الملفات المقررة في Windows
echo    Windows Read-Only File Analyzer
echo ========================================
echo.

echo جاري التحقق من تثبيت Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo خطأ: Python غير مثبت أو غير موجود في PATH
    echo Error: Python is not installed or not in PATH
    echo.
    echo يرجى تثبيت Python من: https://www.python.org/downloads/
    echo Please install Python from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python مثبت بنجاح!
echo Python installed successfully!
echo.

echo جاري تشغيل التطبيق...
echo Starting the application...
echo.

python windows_file_analyzer.py

if errorlevel 1 (
    echo.
    echo حدث خطأ أثناء تشغيل التطبيق
    echo An error occurred while running the application
    pause
)

echo.
echo تم إغلاق التطبيق
echo Application closed
pause