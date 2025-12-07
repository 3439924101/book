# 生成受信任的本地证书（去掉"不安全"提示）

## 方法：使用 mkcert（推荐）

`mkcert` 是一个工具，可以生成本地受信任的 SSL 证书，浏览器会自动信任，不会显示"不安全"。

---

## 第一步：安装 mkcert

### Windows 方式（使用 Chocolatey）：
```powershell
choco install mkcert
```

### Windows 方式（手动安装）：
1. 访问：https://github.com/FiloSottile/mkcert/releases
2. 下载 `mkcert-v1.4.4-windows-amd64.exe`（或最新版本）
3. 重命名为 `mkcert.exe`
4. 放到系统 PATH 目录（如 `C:\Windows\System32\`）或项目目录

### 使用 Scoop（如果已安装）：
```powershell
scoop install mkcert
```

---

## 第二步：安装本地 CA（只需做一次）

```powershell
mkcert -install
```

这会安装一个本地证书颁发机构（CA），浏览器会自动信任它签发的证书。

---

## 第三步：生成证书

在 `bookproject` 目录下运行：

```powershell
cd bookproject
mkcert -key-file ssl/key.pem -cert-file ssl/cert.pem localhost 127.0.0.1
```

这会生成：
- `ssl/key.pem` - 私钥
- `ssl/cert.pem` - 证书

---

## 第四步：复制证书到前端目录

```powershell
Copy-Item bookproject\ssl\cert.pem web\ssl\cert.pem
Copy-Item bookproject\ssl\key.pem web\ssl\key.pem
```

---

## 第五步：重启服务器

1. 重启后端服务器
2. 重启前端服务器
3. 刷新浏览器页面

现在浏览器应该**不会显示"不安全"**了！✅

---

## 验证

访问 `https://localhost:8080`，地址栏应该显示：
- ✅ **锁图标**（而不是"不安全"）
- ✅ **绿色或正常的 HTTPS 标识**

---

## 注意事项

- ⚠️ mkcert 生成的证书**仅用于本地开发**
- ⚠️ 证书有效期是**自动续期**的
- ⚠️ 如果换了电脑，需要重新安装 mkcert 和 CA

---

## 如果不想安装 mkcert

也可以手动将自签名证书添加到系统信任列表（Windows）：

1. 双击 `bookproject/ssl/cert.pem`
2. 点击"安装证书"
3. 选择"本地计算机"
4. 选择"将所有证书放入下列存储"
5. 浏览选择"受信任的根证书颁发机构"
6. 完成安装

但这种方法比较麻烦，推荐使用 mkcert。









