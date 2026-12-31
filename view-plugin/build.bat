@echo off
rem  build.bat <commonlibf4 checkout> <spdlog checkout> <build folder>
set VS=C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools
call "%VS%\VC\Auxiliary\Build\vcvars64.bat" >nul
set PATH=%VS%\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin;%VS%\Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja;%PATH%
cmake -S "%~dp0." -B "%~3" -G Ninja -DCMAKE_BUILD_TYPE=Release "-DCLF4=%~1" "-DSPDLOG=%~2" && cmake --build "%~3" --target P1NCoasterView
