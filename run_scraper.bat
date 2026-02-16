@echo off
echo =============================================
echo   Sahibinden Price Tracker - Daily Scraper
echo   Started at: %date% %time%
echo =============================================
echo.

cd /d "c:\Users\deedr\Desktop\Car-Info-Tracker_"

python -m scraper.main

echo.
echo =============================================
echo   Finished at: %date% %time%
echo =============================================
pause
