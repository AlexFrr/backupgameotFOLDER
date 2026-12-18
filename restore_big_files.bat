@echo off
REM Setzt die aufgeteilten Grossdateien wieder zusammen (GitHub-Limit 100 MB)
cd /d "%~dp0"
powershell -NoProfile -Command "Get-Content SPLIT_FILES.txt | ForEach-Object { $f=$_.Substring(2); $parts=Get-ChildItem ($f+'.part*') | Sort-Object Name; $out=[IO.File]::Create((Join-Path (Get-Location) $f)); foreach($p in $parts){ $b=[IO.File]::ReadAllBytes($p.FullName); $out.Write($b,0,$b.Length) }; $out.Close(); Write-Host ('OK: '+$f) }"
pause
