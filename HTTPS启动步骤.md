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

## 第四步：启动前端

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
   - Local:   http://localhost:8080/
   ```
   ⚠️ **保持这个窗口打开**

---

## 第五步：浏览器访问

1. **打开浏览器**（Chrome/Edge/Firefox）

2. **访问**：`http://localhost:8080`

3. **出现安全警告**（自签名证书的正常现象）：
   
   **Chrome/Edge：**
   - 页面显示"您的连接不是私密连接"
   - 点击 **"高级"** 或 **"Advanced"**
   - 点击 **"继续前往 localhost（不安全）"** 或 **"Proceed to localhost (unsafe)"**
   
   **Firefox：**
   - 页面显示"警告：潜在的安全风险"
   - 点击 **"高级"**
   - 点击 **"接受风险并继续"**

4. **之后即可正常使用**

---

## 总结

- **后端**：在 `bookproject` 目录运行 `run_https.bat`（或对应的命令行）
- **前端**：在 `web` 目录运行 `npm run serve`
- **访问**：浏览器打开 `http://localhost:8080`，遇到安全警告点击"继续访问"

---

## 常见问题

### 1. 提示找不到证书文件？
- **解决**：先运行 `python generate_cert.py` 生成证书

### 2. 提示 `ModuleNotFoundError: No module named 'sslserver'`？
- **解决**：运行 `pip install -r requirements.txt` 安装依赖

### 3. 前端访问不到后端？
- **检查**：确认后端已启动（看到 Starting development server）
- **检查**：确认前端配置是 `https://localhost:8000`
- **检查**：确认浏览器已接受安全警告

### 4. 证书过期了？
- **解决**：重新运行 `python generate_cert.py` 生成新证书

---

## 注意事项

- ⚠️ 这是**自签名证书**，浏览器会显示安全警告，这是**正常现象**
- ⚠️ 证书有效期是**1年**，过期后需要重新生成
- ⚠️ 仅用于**本地开发测试**，不要用于生产环境




