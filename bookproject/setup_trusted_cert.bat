@echo off
chcp 65001 >nul
echo ========================================
echo 一键生成受信任的SSL证书（去掉浏览器"不安全"提示）
echo ========================================
echo.

REM 检查是否在bookproject目录
if not exist "manage.py" (
    echo ❌ 错误：请在 bookproject 目录下运行此脚本
    echo    当前目录：%CD%
    pause
    exit /b 1
)

echo 📦 步骤1：检查 mkcert...
REM 先检查当前目录是否有 mkcert.exe
if exist "mkcert.exe" (
    set MKCERT_CMD=mkcert.exe
    echo ✅ 在当前目录找到 mkcert.exe
) else (
    REM 检查系统PATH中是否有 mkcert
    where mkcert >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        set MKCERT_CMD=mkcert
        echo ✅ 在系统PATH中找到 mkcert
    ) else (
        echo ❌ mkcert 未找到
        echo.
        echo 📥 请先下载 mkcert：
        echo.
        echo    方法1（推荐）：使用自动下载脚本
        echo    运行: powershell -ExecutionPolicy Bypass -File download_mkcert.ps1
        echo.
        echo    方法2：手动下载
        echo    1. 访问：https://github.com/FiloSottile/mkcert/releases
        echo    2. 下载：mkcert-v1.4.4-windows-amd64.exe
        echo    3. 重命名为：mkcert.exe
        echo    4. 放到此目录（bookproject）
        echo.
        echo    方法3：使用 Chocolatey（如果已安装）
        echo    choco install mkcert
        echo.
        echo    方法4：使用 Scoop（如果已安装）
        echo    scoop install mkcert
        echo.
        echo ⏸️  下载完成后，重新运行此脚本
        pause
        exit /b 1
    )
)
echo.

echo 📦 步骤2：安装本地 CA（需要管理员权限，只需做一次）...
%MKCERT_CMD% -install >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ⚠️  需要管理员权限安装本地 CA
    echo    请右键"以管理员身份运行"此脚本
    echo.
    pause
    exit /b 1
)
echo ✅ 本地 CA 已安装
echo.

echo 📦 步骤3：创建 ssl 目录...
if not exist "ssl" (
    mkdir ssl
    echo ✅ ssl 目录已创建
) else (
    echo ✅ ssl 目录已存在
)
echo.

echo 📦 步骤4：生成受信任的证书...
%MKCERT_CMD% -key-file ssl\key.pem -cert-file ssl\cert.pem localhost 127.0.0.1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ 证书生成失败
    pause
    exit /b 1
)
echo ✅ 证书生成成功！
echo    私钥: ssl\key.pem
echo    证书: ssl\cert.pem
echo.

echo 📦 步骤5：复制证书到前端目录...
if not exist "..\web\ssl" (
    mkdir ..\web\ssl
    echo ✅ 创建前端 ssl 目录
)

copy /Y ssl\cert.pem ..\web\ssl\cert.pem >nul
copy /Y ssl\key.pem ..\web\ssl\key.pem >nul
if %ERRORLEVEL% EQU 0 (
    echo ✅ 证书已复制到前端目录
) else (
    echo ⚠️  证书复制失败，请手动复制：
    echo    bookproject\ssl\cert.pem → web\ssl\cert.pem
    echo    bookproject\ssl\key.pem → web\ssl\key.pem
)
echo.

echo ========================================
echo ✅ 完成！
echo ========================================
echo.
echo 📝 下一步操作：
echo    1. 重启后端服务器（停止后重新运行 run_https.bat）
echo    2. 重启前端服务器
echo    3. 刷新浏览器页面
echo.
echo 💡 现在浏览器应该不会显示"不安全"了！
echo.
pause
