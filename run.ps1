# محلل الملفات المقررة في Windows - Windows Read-Only File Analyzer
# PowerShell Script

# تعيين ترميز UTF-8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   محلل الملفات المقررة في Windows" -ForegroundColor Yellow
Write-Host "   Windows Read-Only File Analyzer" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# التحقق من تثبيت Python
Write-Host "جاري التحقق من تثبيت Python..." -ForegroundColor Green
Write-Host "Checking Python installation..." -ForegroundColor Green

try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Python مثبت بنجاح!" -ForegroundColor Green
        Write-Host "Python installed successfully!" -ForegroundColor Green
        Write-Host "الإصدار / Version: $pythonVersion" -ForegroundColor Cyan
    } else {
        throw "Python not found"
    }
} catch {
    Write-Host "خطأ: Python غير مثبت أو غير موجود في PATH" -ForegroundColor Red
    Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "يرجى تثبيت Python من: https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "Please install Python from: https://www.python.org/downloads/" -ForegroundColor Yellow
    Read-Host "اضغط Enter للخروج / Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "جاري تشغيل التطبيق..." -ForegroundColor Green
Write-Host "Starting the application..." -ForegroundColor Green
Write-Host ""

# تشغيل التطبيق
try {
    python windows_file_analyzer.py
} catch {
    Write-Host ""
    Write-Host "حدث خطأ أثناء تشغيل التطبيق" -ForegroundColor Red
    Write-Host "An error occurred while running the application" -ForegroundColor Red
    Write-Host "الخطأ / Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "تم إغلاق التطبيق" -ForegroundColor Yellow
Write-Host "Application closed" -ForegroundColor Yellow
Read-Host "اضغط Enter للخروج / Press Enter to exit"