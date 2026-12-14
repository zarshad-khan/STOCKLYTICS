@echo off
echo Building C++ backend...
g++ -std=c++17 -O2 backend\main.cpp -o backend\stockbackend.exe && echo Done. || echo FAILED - install MinGW-w64 (g++) and add it to PATH.
pause
