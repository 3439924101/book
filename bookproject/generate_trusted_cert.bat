@echo off
REM 使用 mkcert 生成受信任的本地证书（去掉"不安全"提示）

echo ========================================
echo 生成受信任的本地 SSL 证书
echo ========================================
echo.

REM 检查 mkcert 是否已安装
where mkcert >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ mkcert 未安装
    echo.
    echo 请先安装 mkcert：
    echo 1. 使用 Chocolatey: choco install mkcert
    echo 2. 使用 Scoop: scoop install mkcert
    echo 3. 手动下载: https://github.com/FiloSottile/mkcert/releases
    echo.
    pause
    exit /b 1
)

echo ✅ mkcert 已安装
echo.

REM 检查并安装本地 CA
echo 检查本地 CA...
mkcert -install >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ✅ 本地 CA 已安装
) else (
    echo ⚠️  正在安装本地 CA（可能需要管理员权限）...
    mkcert -install
    if %ERRORLEVEL% NEQ 0 (
        echo ❌ 本地 CA 安装失败，请以管理员身份运行
        pause
        exit /b 1
    )
    echo ✅ 本地 CA 安装成功
)

echo.

REM 创建 ssl 目录
if not exist "ssl" (
    mkdir ssl
    echo ✅ 创建 ssl 目录
)

REM 生成证书
echo 正在生成证书...
mkcert -key-file ssl\key.pem -cert-file ssl\cert.pem localhost 127.0.0.1

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ 证书生成成功！
    echo    私钥: ssl\key.pem
    echo    证书: ssl\cert.pem
    echo.
    
    REM 复制到前端目录
    if not exist "..\web\ssl" (
        mkdir ..\web\ssl
    )
    
    copy /Y ssl\cert.pem ..\web\ssl\cert.pem >nul
    copy /Y ssl\key.pem ..\web\ssl\key.pem >nul
    
    echo ✅ 证书已复制到前端目录
    echo.
    echo ========================================
    echo 完成！现在浏览器不会显示'不安全'了
    echo 请重启前后端服务器
    echo ========================================
) else (
    echo ❌ 证书生成失败
    pause
    exit /b 1
)

pause









