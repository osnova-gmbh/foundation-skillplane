@echo off
rem Make the agent skills in .agents\skills visible to Claude Code as .claude\skills.
rem Git stores .claude\skills as a symbolic link. On Windows without symlink support
rem git checks it out as a small text file, so replace it with a directory junction
rem (no admin rights needed) and tell git to leave that path alone.
rem Run it again after moving the repo: it re-creates a junction that points elsewhere.
rem It never deletes a real folder. Place this file at the project root.
rem POSIX hosts use link-skills.sh. Source: Foundation assets/links.
setlocal
cd /d "%~dp0"
set "LINK=%CD%\.claude\skills"
set "TARGET=%CD%\.agents\skills"
if not exist "%TARGET%\" (echo %TARGET% is missing. & exit /b 1)

rem Classify what is at .claude\skills: none, junction, file or dir.
for /f "delims=" %%K in ('powershell -NoProfile -Command "$i = Get-Item -LiteralPath $env:LINK -Force -ErrorAction SilentlyContinue; if (-not $i) {'none'} elseif ($i.LinkType) {'junction ' + $i.Target} elseif ($i.PSIsContainer) {'dir'} else {'file'}"') do set "KIND=%%K"

if "%KIND%"=="none" goto :link
if "%KIND%"=="dir" goto :realdir
if "%KIND%"=="file" goto :file
if /i "%KIND%"=="junction %TARGET%" (
  echo .claude\skills already points to .agents\skills.
  goto :eof
)
rem A junction or symlink to another path, for example after the repo was moved,
rem or a broken one. rmdir removes only the link, never the folder it points to.
echo Replacing the stale link .claude\skills ^(%KIND:junction =%^).
rmdir ".claude\skills" || (echo Could not remove the old link. & exit /b 1)
goto :link

:file
rem Only the placeholder git writes: a small text file naming .agents.
for %%F in (".claude\skills") do set "SIZE=%%~zF"
if %SIZE% GEQ 100 goto :otherfile
findstr /c:".agents" ".claude\skills" >nul || goto :otherfile
del /q ".claude\skills" || (echo Could not remove .claude\skills. & exit /b 1)
goto :link

:otherfile
echo .claude\skills is a file that is not git's link placeholder. Left it alone.
echo Move it away, then run link-skills.cmd again.
exit /b 1

:realdir
echo .claude\skills is a real folder, not a link. Left it alone.
echo Move its contents away, delete the folder, then run link-skills.cmd again.
exit /b 1

:link
if not exist ".claude" mkdir ".claude"
mklink /J ".claude\skills" ".agents\skills" >nul || (echo Could not create the junction. & exit /b 1)
git update-index --skip-worktree .claude/skills 2>nul
echo Linked .claude\skills to .agents\skills.
