@echo off
if not exist bin mkdir bin
cobc -x -free -o bin\bankcore.exe cobol\bankcore.cob
if errorlevel 1 (
    echo Build failed
) else (
    echo Build successful
)
pause