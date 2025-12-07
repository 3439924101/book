# SSL证书配置指南（去掉浏览器"不安全"提示）

## 🎯 目标
生成受信任的本地SSL证书，让浏览器不再显示"不安全"警告。

---

## 🚀 快速开始（推荐）

### 方法1：使用一键脚本（最简单）

1. **下载 mkcert**（只需做一次）
   - 访问：https://github.com/FiloSottile/mkcert/releases
   - 下载：`mkcert-v1.4.4-windows-amd64.exe`（或最新版本）
   - 重命名为：`mkcert.exe`
   - 放到 `bookproject` 目录（与 `setup_trusted_cert.bat` 同一目录）

2. **运行脚本**
   ```cmd
   cd bookproject
   setup_trusted_cert.bat
   ```
   ⚠️ **注意**：首次运行需要**以管理员身份运行**（右键 → 以管理员身份运行）

3. **重启服务器**
   - 停止后端服务器（Ctrl+C）
   - 重新运行 `run_https.bat`
   - 重启前端服务器
   - 刷新浏览器页面

---

## 📝 手动操作（如果脚本失败）

### 步骤1：安装 mkcert

**方法A：手动下载（推荐）**
1. 访问：https://github.com/FiloSottile/mkcert/releases
2. 下载：`mkcert-v1.4.4-windows-amd64.exe`
3. 重命名为：`mkcert.exe`
4. 放到 `bookproject` 目录或 `C:\Windows\System32\`

**方法B：使用 Chocolatey（如果已安装）**
```powershell
choco install mkcert
```

**方法C：使用 Scoop（如果已安装）**
```powershell
scoop install mkcert
```

### 步骤2：安装本地 CA（只需做一次，需要管理员权限）

```cmd
cd bookproject
mkcert -install
```

### 步骤3：生成证书

```cmd
cd bookproject
mkcert -key-file ssl\key.pem -cert-file ssl\cert.pem localhost 127.0.0.1
```

### 步骤4：复制证书到前端目录

```cmd
# 创建前端ssl目录（如果不存在）
if not exist "..\web\ssl" mkdir ..\web\ssl

# 复制证书文件
copy ssl\cert.pem ..\web\ssl\cert.pem
copy ssl\key.pem ..\web\ssl\key.pem
```

### 步骤5：重启服务器

1. 停止后端服务器（Ctrl+C）
2. 重新运行 `run_https.bat`
3. 重启前端服务器
4. 刷新浏览器页面

---

## ✅ 验证

访问 `https://localhost:8080`，地址栏应该显示：
- ✅ **锁图标**（而不是"不安全"）
- ✅ **正常的 HTTPS 标识**

---

## ❓ 常见问题

### Q1: 提示"mkcert 未安装"？
**A:** 请先下载 mkcert.exe 并放到 bookproject 目录或系统 PATH 目录。

### Q2: 提示"需要管理员权限"？
**A:** 右键脚本 → 以管理员身份运行。

### Q3: 证书生成后还是显示"不安全"？
**A:** 
1. 确认已重启前后端服务器
2. 清除浏览器缓存
3. 尝试无痕模式访问

### Q4: 其他同学如何配置？
**A:** 
1. 每个同学都需要在自己的电脑上运行 `setup_trusted_cert.bat`
2. 只需安装一次本地 CA（`mkcert -install`）
3. 每次克隆项目后，重新生成证书即可

---

## 📌 注意事项

- ⚠️ mkcert 生成的证书**仅用于本地开发**
- ⚠️ 证书有效期是**自动续期**的
- ⚠️ 如果换了电脑，需要重新安装 mkcert 和 CA
- ⚠️ 每个同学都需要在自己的电脑上执行一次 `mkcert -install`

---

## 🎓 给其他同学的说明

**第一次配置：**
1. 下载 `mkcert.exe` 放到 `bookproject` 目录
2. 右键 `setup_trusted_cert.bat` → 以管理员身份运行
3. 重启服务器

**之后每次：**
- 直接运行 `run_https.bat` 启动服务器即可
- 如果证书过期，重新运行 `setup_trusted_cert.bat`









