@echo off
setlocal
set "SRC=%~dp0workbuddy-skill"
set "DST=%USERPROFILE%\.workbuddy\skills\companion-anchor"
if not exist "%SRC%\SKILL.md" (
  echo [ERROR] workbuddy-skill\SKILL.md not found next to this script.
  exit /b 1
)
if not exist "%USERPROFILE%\.workbuddy\skills" mkdir "%USERPROFILE%\.workbuddy\skills"
xcopy /E /I /Y "%SRC" "%DST" >nul
echo [OK] Installed WorkBuddy skill to: %DST%
echo Restart WorkBuddy, then name a version (e.g. "上暗恋版" / "换凯尔希版" / "状态卡").
endlocal
