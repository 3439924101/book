# 下载 mkcert 工具
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "下载 mkcert 工具" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$mkcertUrl = "https://github.com/FiloSottile/mkcert/releases/download/v1.4.4/mkcert-v1.4.4-windows-amd64.exe"
$mkcertPath = Join-Path $PSScriptRoot "mkcert.exe"

Write-Host "正在下载 mkcert..." -ForegroundColor Yellow
Write-Host "下载地址: $mkcertUrl" -ForegroundColor Gray
Write-Host "保存位置: $mkcertPath" -ForegroundColor Gray
Write-Host ""

try {
    # 使用 Invoke-WebRequest 下载
    Invoke-WebRequest -Uri $mkcertUrl -OutFile $mkcertPath -UseBasicParsing
    
    if (Test-Path $mkcertPath) {
        Write-Host "✅ mkcert 下载成功！" -ForegroundColor Green
        Write-Host "文件位置: $mkcertPath" -ForegroundColor Green
        Write-Host ""
        Write-Host "下一步：运行 setup_trusted_cert.bat" -ForegroundColor Cyan
    } else {
        Write-Host "❌ 下载失败，文件不存在" -ForegroundColor Red
    }
} catch {
    Write-Host "❌ 下载失败: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "请手动下载：" -ForegroundColor Yellow
    Write-Host "1. 访问: https://github.com/FiloSottile/mkcert/releases" -ForegroundColor Yellow
    Write-Host "2. 下载: mkcert-v1.4.4-windows-amd64.exe" -ForegroundColor Yellow
    Write-Host "3. 重命名为: mkcert.exe" -ForegroundColor Yellow
    Write-Host "4. 放到: $PSScriptRoot" -ForegroundColor Yellow
}

Write-Host ""
pause









