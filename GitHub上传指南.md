# 汽车竞品分析工具 v1.0 - GitHub上传指南

## 一、在GitHub创建新仓库

1. 访问：https://github.com/new
2. 填写信息：
   - Repository name: `auto-analysis-v1.0`
   - Description: `汽车竞品分析工具 v1.0 - 汽车之家数据分析系统`
   - Public/Private: 根据需要选择
3. **不要**勾选 "Initialize this repository with a README"
4. 点击 "Create repository"

## 二、本地配置Git

### 方法1：自动上传（推荐）

执行以下命令（将 `YOUR_USERNAME` 替换为您的GitHub用户名，`auto-analysis-v1.0` 替换为您创建的仓库名）：

```bash
cd "d:\yanjing3\Desktop\mkt analysis\v1.0"
git init
git add .
git commit -m "Initial commit: 汽车竞品分析工具 v1.0"
git remote add origin https://github.com/YOUR_USERNAME/auto-analysis-v1.0.git
git branch -M main
git push -u origin main
```

### 方法2：手动上传（如果方法1失败）

1. 访问您创建的GitHub仓库
2. 点击 "Upload files" 按钮
3. 将 v1.0 文件夹中的所有文件拖拽上传
4. 填写提交信息：
   - Commit message: `Initial commit: 汽车竞品分析工具 v1.0`
5. 点击 "Commit changes"

## 三、配置GitHub身份认证

如果推送时提示需要认证，请：

### 选项A：使用Personal Access Token (PAT)

1. 在GitHub访问：Settings → Developer settings → Personal access tokens → Tokens (classic)
2. 点击 "Generate new token (classic)"
3. 勾选 `repo` 权限
4. 点击 "Generate token"
5. 复制token（只显示一次，请妥善保存）
6. 在Git推送时，用户名输入GitHub用户名，密码输入这个token（不是GitHub密码）

### 选项B：使用GitHub CLI

1. 安装GitHub CLI: 下载 https://cli.github.com/
2. 运行: `gh auth login`
3. 按提示完成认证

## 四、下载和使用

### 在新电脑上使用：

1. **克隆仓库**（如果您已上传到GitHub）：

```bash
# 方法的1：HTTPS方式
git clone https://github.com/YOUR_USERNAME/auto-analysis-v1.0.git

# 方法2：下载ZIP（如果不想用Git）
# 访问 https://github.com/YOUR_USERNAME/auto-analysis-v1.0
# 点击 "Code" 按钮，选择 "Download ZIP"
```

2. **安装依赖**：

```bash
cd auto-analysis-v1.0
# 双击运行：安装依赖.bat
```

3. **启动应用**：

```bash
# MVP版本
双击运行：启动MVP版本.bat

# 或 真实版本
双击运行：启动真实版本.bat
```

### 如果选择下载ZIP方式（不使用Git）：

1. 访问GitHub仓库
2. 点击 "Code" 按钮
3. 选择 "Download ZIP"
4. 解压ZIP文件
5. 解压后的文件夹就是完整的项目

## 五、确保正常打开的注意事项

### 必须的条件：

✅ **Python环境**
- Python 3.11 或更高版本（推荐3.14）
- 下载地址: https://www.python.org/downloads/

✅ **网络连接**
- 首次运行需要安装依赖包
- 真实版本需要访问汽车之家网站

✅ **Chrome浏览器**
- 真实版本需要Chrome浏览器
- ChromeDriver会自动下载

### 可能的问题和解决方案：

**Q: 启动失败，提示缺少模块？**
A: 运行 `安装依赖.bat`

**Q: 端口被占用？**
A: 关闭旧窗口，重新运行启动脚本

**Q: 无法访问网站？**
A: 使用 `http://127.0.0.1:8501` 代替 `http://localhost:8501`

## 六、项目备份建议

### 备份方案：

1. **GitHub云端备份**（推荐）
   - 将项目上传到GitHub
   - 永久保存，可随时下载

2. **本地ZIP备份**
   - 将 v1.0 文件夹打包成ZIP
   - 保存到云盘或U盘

3. **GitHub Releases**
   - 在GitHub创建Release版本
   - 为每个版本打标签

### 本地ZIP创建方法（Windows）：

```
1. 右键点击 v1.0 文件夹
2. 选择 "发送到" → "压缩(zipped)文件夹"
3. 重命名: auto-analysis-v1.0-backup.zip
```

## 七、后续更新

### 如果需要更新代码：

```bash
# 查看修改
git status

# 添加修改
git add .

# 提交修改
git commit -m "更新说明"

# 推送到GitHub
git push
```

## 八、重要提示

⚠️ **不要上传到GitHub的文件**（已在.gitignore中配置）：
- logs/ (日志文件)
- temp/ (临时文件)
- outputs/*.xlsx (输出文件)
- outputs/*.zip (压缩文件)
- __pycache__/ (Python缓存)

✅ **应该上传的文件**：
- app.py, app_real.py
- core/, ui/, utils/ 目录
- config.py, requirements.txt
- *.bat 批处理脚本
- README.md, 说明书.txt

---

## 快速参考

### 常用Git命令：

```bash
git init                 # 初始化仓库
git add .                # 添加所有文件
git commit -m "说明"     # 提交修改
git push                 # 推送到GitHub
git pull                 # 拉取更新
git clone <URL>          # 克隆仓库
```

### 访问地址：

- MVP版本: http://127.0.0.1:8501
- 真实版本: http://127.0.0.1:8502

---

如有问题，请参考：
- GitHub文档: https://docs.github.com/
- Git文档: https://git-scm.com/docs
