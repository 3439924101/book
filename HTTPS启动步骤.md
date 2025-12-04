# HTTPS 启动步骤（详细版）

## 第一步：生成 SSL 证书（只需做一次）

1. **打开命令行**（cmd 或 PowerShell）

2. **进入后端目录**：
   ```
   cd bookproject
   ```
   如果项目在 `C:\pycharm\xg\python_book-master-2b4fb2a040736c724af8b7be2cf8f05c2c9c95a4`，完整命令是：
   ```
   cd C:\pycharm\xg\python_book-master-2b4fb2a040736c724af8b7be2cf8f05c2c9c95a4\bookproject
   ```

3. **运行证书生成脚本**：
   ```
   python generate_cert.py
   ```

4. **看到类似输出表示成功**：
   ```
   ✅ 证书生成成功！
      私钥: C:\...\bookproject\ssl\key.pem
      证书: C:\...\bookproject\ssl\cert.pem
   ```

5. **检查证书文件是否存在**：
   ```
   dir ssl
   ```
   应该能看到 `cert.pem` 和 `key.pem` 两个文件

---

## 第二步：检查前端配置

1. **打开文件**：`web/src/store/constants.js`

2. **确认第9行是**：
   ```javascript
   export const BASE_URL = 'https://localhost:8000'
   ```
   如果不是，改成这个

---

## 第三步：启动后端服务器（HTTPS）

1. **确保在 `bookproject` 目录下**

2. **安装依赖**（如果还没安装）：
   ```
   pip install -r requirements.txt
   ```

3. **启动 HTTPS 服务器**（二选一）：
   
   **方式1：双击运行**
   - 双击 `bookproject` 文件夹里的 `run_https.bat` 文件
   
   **方式2：命令行运行**
   - 在命令行执行：
     ```
     python manage.py runsslserver 0.0.0.0:8000 --certificate ssl\cert.pem --key ssl\key.pem
     ```

4. **看到类似输出表示启动成功**：
   ```
   Starting development server at https://0.0.0.0:8000/
   Quit the server with CTRL-BREAK.
   ```
   ⚠️ **保持这个窗口打开，不要关闭**

---

## 第四步：复制证书到前端目录（只需做一次）

1. **确保后端证书已生成**（第一步已完成）

2. **证书已自动复制到前端目录**（`web/ssl/`）
   - 如果证书不存在，可以手动复制：
     - 从 `bookproject/ssl/cert.pem` 复制到 `web/ssl/cert.pem`
     - 从 `bookproject/ssl/key.pem` 复制到 `web/ssl/key.pem`

---

## 第五步：启动前端（HTTPS）

1. **打开新的命令行窗口**（不要关闭后端窗口）

2. **进入前端目录**：
   ```
   cd web
   ```
   完整路径示例：
   ```
   cd C:\pycharm\xg\python_book-master-2b4fb2a040736c724af8b7be2cf8f05c2c9c95a4\web
   ```

3. **安装依赖**（首次需要）：
   ```
   npm install
   ```

4. **启动前端**：
   ```
   npm run serve
   ```

5. **看到类似输出表示启动成功**：
   ```
   App running at:
   - Local:   https://localhost:8080/
   ```
   ⚠️ **注意：现在显示的是 `https://` 而不是 `http://`**
   ⚠️ **保持这个窗口打开**

---

## 第六步：浏览器访问

1. **打开浏览器**（Chrome/Edge/Firefox）

2. **访问**：`https://localhost:8080`（注意是 `https`）

3. **出现安全警告**（自签名证书的正常现象）：
   
   **Chrome/Edge：**
   - 页面显示"您的连接不是私密连接"
   - 点击 **"高级"** 或 **"Advanced"**
   - 点击 **"继续前往 localhost（不安全）"** 或 **"Proceed to localhost (unsafe)"**
   
   **Firefox：**
   - 页面显示"警告：潜在的安全风险"
   - 点击 **"高级"**
   - 点击 **"接受风险并继续"**

4. **之后即可正常使用 HTTPS**

---

## 总结

- **后端**：在 `bookproject` 目录运行 `run_https.bat`（或对应的命令行）
  - 后端地址：`https://localhost:8000`
- **前端**：在 `web` 目录运行 `npm run serve`
  - 前端地址：`https://localhost:8080`
- **访问**：浏览器打开 `https://localhost:8080`，遇到安全警告点击"继续访问"
- **协议**：前后端都使用 HTTPS，更加安全规范

---

## 常见问题

### 1. 提示找不到证书文件？
- **解决**：先运行 `python generate_cert.py` 生成证书

### 2. 提示 `ModuleNotFoundError: No module named 'sslserver'`？
- **解决**：运行 `pip install -r requirements.txt` 安装依赖

### 3. 前端访问不到后端？
- **检查**：确认后端已启动（看到 Starting development server）
- **检查**：确认前端配置是 `https://localhost:8000`（`web/src/store/constants.js`）
- **检查**：确认浏览器已接受安全警告（前端和后端都需要接受）

### 4. 前端启动时提示找不到证书文件？
- **检查**：确认 `web/ssl/cert.pem` 和 `web/ssl/key.pem` 存在
- **解决**：如果不存在，从 `bookproject/ssl/` 复制到 `web/ssl/`

### 5. 证书过期了？
- **解决**：重新运行 `python generate_cert.py` 生成新证书
- **注意**：生成后需要重新复制到 `web/ssl/` 目录

---

## 注意事项

- ⚠️ 这是**自签名证书**，浏览器会显示安全警告，这是**正常现象**
- ⚠️ 证书有效期是**1年**，过期后需要重新生成
- ⚠️ 仅用于**本地开发测试**，不要用于生产环境

---

## 🎯 去掉"不安全"提示（可选）

如果你不想看到浏览器地址栏的"不安全"提示，可以使用 **mkcert** 生成受信任的本地证书：

### 方法 1：使用自动脚本（推荐）

1. **安装 mkcert**（如果还没安装）：
   - 使用 Chocolatey: `choco install mkcert`
   - 或访问：https://github.com/FiloSottile/mkcert/releases

2. **运行脚本**：
   ```bash
   cd bookproject
   generate_trusted_cert.bat
   ```
   （Windows PowerShell 用户可以使用 `generate_trusted_cert.ps1`）

3. **重启前后端服务器**

4. **刷新浏览器**，现在应该不会显示"不安全"了！✅

### 方法 2：手动操作

详细步骤请查看：`bookproject/generate_trusted_cert.md`

---

## 两种证书的区别

| 特性 | 自签名证书（当前） | mkcert 证书（推荐） |
|------|------------------|-------------------|
| 浏览器显示 | ⚠️ "不安全" | ✅ 正常锁图标 |
| 安装难度 | ✅ 简单 | ⚠️ 需要安装 mkcert |
| 信任状态 | ❌ 不受信任 | ✅ 自动受信任 |
| 适用场景 | 快速测试 | 日常开发 |







