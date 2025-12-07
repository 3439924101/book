# PowerShell 脚本：使用 mkcert 生成受信任的本地证书
# 这个脚本会自动检查并安装 mkcert，然后生成证书

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "生成受信任的本地 SSL 证书" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查 mkcert 是否已安装
$mkcertInstalled = $false
try {
    $null = mkcert -version 2>&1
    $mkcertInstalled = $true
    Write-Host "✅ mkcert 已安装" -ForegroundColor Green
} catch {
    Write-Host "❌ mkcert 未安装" -ForegroundColor Red
}

# 如果未安装，提示用户安装
if (-not $mkcertInstalled) {
    Write-Host ""
    Write-Host "需要先安装 mkcert：" -ForegroundColor Yellow
    Write-Host "1. 使用 Chocolatey: choco install mkcert" -ForegroundColor Yellow
    Write-Host "2. 使用 Scoop: scoop install mkcert" -ForegroundColor Yellow
    Write-Host "3. 手动下载: https://github.com/FiloSottile/mkcert/releases" -ForegroundColor Yellow
    Write-Host ""
    $install = Read-Host "是否已安装 mkcert？(y/n)"
    if ($install -ne "y") {
        Write-Host "请先安装 mkcert，然后重新运行此脚本" -ForegroundColor Red
        exit 1
    }
    
    # 再次检查
    try {
        $null = mkcert -version 2>&1
        $mkcertInstalled = $true
    } catch {
        Write-Host "❌ 仍然检测不到 mkcert，请确保已正确安装并添加到 PATH" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""

# 检查是否已安装本地 CA
Write-Host "检查本地 CA..." -ForegroundColor Cyan
try {
    $caCheck = mkcert -CAROOT 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ 本地 CA 已安装: $caCheck" -ForegroundColor Green
    } else {
        Write-Host "⚠️  需要安装本地 CA..." -ForegroundColor Yellow
        Write-Host "正在安装本地 CA（需要管理员权限）..." -ForegroundColor Yellow
        mkcert -install
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ 本地 CA 安装成功" -ForegroundColor Green
        } else {
            Write-Host "❌ 本地 CA 安装失败，请以管理员身份运行" -ForegroundColor Red
            exit 1
        }
    }
} catch {
    Write-Host "❌ 无法检查本地 CA" -ForegroundColor Red
    exit 1
}

Write-Host ""

# 创建 ssl 目录
$sslDir = Join-Path $PSScriptRoot "ssl"
if (-not (Test-Path $sslDir)) {
    New-Item -ItemType Directory -Path $sslDir | Out-Null
    Write-Host "✅ 创建 ssl 目录" -ForegroundColor Green
}

# 生成证书
Write-Host "正在生成证书..." -ForegroundColor Cyan
$keyFile = Join-Path $sslDir "key.pem"
$certFile = Join-Path $sslDir "cert.pem"

mkcert -key-file $keyFile -cert-file $certFile localhost 127.0.0.1

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ 证书生成成功！" -ForegroundColor Green
    Write-Host "   私钥: $keyFile" -ForegroundColor Gray
    Write-Host "   证书: $certFile" -ForegroundColor Gray
    Write-Host ""
    
    # 复制到前端目录
    $webSslDir = Join-Path $PSScriptRoot "..\web\ssl"
    if (-not (Test-Path $webSslDir)) {
        New-Item -ItemType Directory -Path $webSslDir | Out-Null
    }
    
    Copy-Item $certFile (Join-Path $webSslDir "cert.pem") -Force
    Copy-Item $keyFile (Join-Path $webSslDir "key.pem") -Force
    
    Write-Host "✅ 证书已复制到前端目录" -ForegroundColor Green
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "完成！现在浏览器不会显示'不安全'了" -ForegroundColor Green
    Write-Host "请重启前后端服务器" -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Cyan
} else {
    Write-Host "❌ 证书生成失败" -ForegroundColor Red
    exit 1
}









