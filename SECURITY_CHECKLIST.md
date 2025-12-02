# 🔒 安全检查清单

## 1. 敏感信息清理

### 需要立即处理的文件

#### ✅ .env.production
```bash
# 当前状态: 包含真实API密钥
DASHSCOPE_API_KEY=sk-c2479266190e4ce6b8a7d9e8a2cea59b

# 修改为:
DASHSCOPE_API_KEY=YOUR_DASHSCOPE_API_KEY
```

#### ✅ server/.env.example
```bash
# 当前状态: 包含真实API密钥
DASHSCOPE_API_KEY=sk-c2479266190e4ce6b8a7d9e8a2cea59b

# 修改为:
DASHSCOPE_API_KEY=YOUR_DASHSCOPE_API_KEY
```

#### ✅ server/config.py
```python
# 当前状态: 有默认的不安全值
JWT_SECRET: str = os.environ.get("JWT_SECRET", "your-super-secret-key-change-in-production")

# 修改为: 必须从环境变量获取，没有默认值
JWT_SECRET: str = os.environ.get("JWT_SECRET")

# 添加启动验证
if not JWT_SECRET:
    raise ValueError("生产环境必须设置JWT_SECRET")
```

---

## 2. 代码安全加固

### 2.1 添加配置验证

在 `server/config.py` 中添加：

```python
def validate_production_config():
    """验证生产环境配置"""
    errors = []
    
    # 检查JWT密钥
    if not settings.JWT_SECRET:
        errors.append("JWT_SECRET未设置")
    elif settings.JWT_SECRET == "your-super-secret-key-change-in-production":
        errors.append("JWT_SECRET使用了默认值，不安全")
    elif len(settings.JWT_SECRET) < 32:
        errors.append("JWT_SECRET长度不足32位")
    
    # 检查AI密钥
    if not settings.DASHSCOPE_API_KEY:
        errors.append("DASHSCOPE_API_KEY未设置")
    elif settings.DASHSCOPE_API_KEY.startswith("YOUR_"):
        errors.append("DASHSCOPE_API_KEY未配置真实值")
    
    # 检查DEBUG模式
    if settings.DEBUG and os.environ.get("ENVIRONMENT") == "production":
        errors.append("生产环境不应开启DEBUG模式")
    
    # 检查数据库URL
    if "postgres:postgres@" in settings.DATABASE_URL:
        errors.append("数据库使用了默认密码，不安全")
    
    if errors:
        raise ValueError(f"配置验证失败:\n" + "\n".join(f"- {e}" for e in errors))
    
    return True
```

在 `server/main.py` 启动时调用：

```python
from config import settings, validate_production_config

# 启动时验证配置
if not settings.DEBUG:
    validate_production_config()
```

### 2.2 添加速率限制

安装依赖：
```bash
pip install slowapi
```

在 `server/main.py` 中添加：

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
```

在 `server/api/food_analysis.py` 中添加：

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.post("/analyze")
@limiter.limit("10/minute")  # 每分钟最多10次
async def analyze_food(...):
    ...
```

### 2.3 更新CORS配置

在 `server/main.py` 中修改：

```python
from fastapi.middleware.cors import CORSMiddleware

# 根据环境配置CORS
if settings.DEBUG:
    # 开发环境允许所有来源
    origins = ["*"]
else:
    # 生产环境只允许特定域名
    allowed_origins = os.environ.get("ALLOWED_ORIGINS", "")
    origins = [origin.strip() for origin in allowed_origins.split(",") if origin.strip()]
    
    if not origins:
        raise ValueError("生产环境必须设置ALLOWED_ORIGINS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
```

### 2.4 安全的错误处理

在 `server/api/food_analysis.py` 中修改：

```python
except Exception as e:
    logger.error(f"食物分析失败: {str(e)}")
    
    # 生产环境不返回详细错误
    if settings.DEBUG:
        error_detail = f"分析失败: {str(e)}"
    else:
        error_detail = "分析失败，请稍后重试"
    
    # 检查特定错误类型
    error_msg = str(e).lower()
    if "quota" in error_msg and "exceeded" in error_msg:
        raise HTTPException(
            status_code=429, 
            detail="AI服务配额已用完，请稍后再试"
        )
    
    raise HTTPException(status_code=500, detail=error_detail)
```

### 2.5 添加请求日志（不记录敏感信息）

在 `server/main.py` 中添加：

```python
from fastapi import Request
import time

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # 记录请求（不记录敏感头）
    logger.info(f"请求: {request.method} {request.url.path}")
    
    response = await call_next(request)
    
    # 记录响应时间
    process_time = time.time() - start_time
    logger.info(f"响应: {response.status_code} - {process_time:.2f}s")
    
    return response
```

---

## 3. 数据库安全

### 3.1 更改默认密码

在 `docker-compose.yml` 中：

```yaml
postgres:
  environment:
    POSTGRES_PASSWORD: ${DB_PASSWORD}  # 从环境变量读取
```

在 `.env` 中设置强密码：

```bash
# 生成强密码
python3 -c "import secrets; print('DB_PASSWORD=' + secrets.token_urlsafe(24))"
```

### 3.2 限制数据库访问

在 `docker-compose.yml` 中：

```yaml
postgres:
  # 不要暴露端口到外网
  expose:
    - "5432"
  # 或者只允许本地访问
  # ports:
  #   - "127.0.0.1:5432:5432"
```

### 3.3 启用SSL连接

在 `server/config.py` 中：

```python
DATABASE_URL: str = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/pet_butler?sslmode=require"
)
```

---

## 4. 文件上传安全

### 4.1 验证文件类型

在 `server/api/food_analysis.py` 中已有：

```python
# 验证文件类型
if not image.content_type.startswith('image/'):
    raise HTTPException(status_code=400, detail="只支持图片文件")

# 验证文件大小
if selectedFile.value.size > 10 * 1024 * 1024:
    raise HTTPException(status_code=400, detail="文件大小不能超过10MB")
```

### 4.2 添加文件扫描（可选）

```python
import magic

def validate_image_file(file_data: bytes) -> bool:
    """验证文件是否为真实的图片"""
    mime = magic.from_buffer(file_data, mime=True)
    return mime.startswith('image/')
```

---

## 5. 前端安全

### 5.1 移除控制台日志

在生产构建时移除 console.log：

```javascript
// web/vite.config.js
export default defineConfig({
  build: {
    minify: 'terser',
    terserOptions: {
      compress: {
        drop_console: true,  // 移除console
        drop_debugger: true  // 移除debugger
      }
    }
  }
})
```

### 5.2 添加安全头

在 Nginx 配置中添加：

```nginx
# 安全头
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';" always;
```

---

## 6. Git安全

### 6.1 清理Git历史中的敏感信息

如果已经提交了敏感信息：

```bash
# 安装BFG Repo-Cleaner
brew install bfg  # macOS
# 或下载: https://rtyley.github.io/bfg-repo-cleaner/

# 删除包含密钥的文件
bfg --delete-files .env
bfg --delete-files .env.production

# 替换密钥字符串
echo "sk-c2479266190e4ce6b8a7d9e8a2cea59b" > passwords.txt
bfg --replace-text passwords.txt

# 清理
git reflog expire --expire=now --all
git gc --prune=now --aggressive

# 强制推送（警告：会改写历史）
git push --force
```

### 6.2 添加pre-commit钩子

创建 `.git/hooks/pre-commit`：

```bash
#!/bin/bash

# 检查是否包含敏感信息
if git diff --cached | grep -E "sk-[a-zA-Z0-9]{32}"; then
    echo "❌ 错误: 检测到API密钥，请移除后再提交"
    exit 1
fi

if git diff --cached | grep -E "postgres:postgres@"; then
    echo "❌ 错误: 检测到默认数据库密码，请移除后再提交"
    exit 1
fi

echo "✅ 安全检查通过"
exit 0
```

```bash
chmod +x .git/hooks/pre-commit
```

---

## 7. 监控和告警

### 7.1 设置日志监控

```bash
# 监控错误日志
docker-compose logs -f backend | grep ERROR

# 监控API调用
docker-compose logs -f backend | grep "POST /api"
```

### 7.2 设置告警（可选）

使用工具如：
- Sentry (错误追踪)
- Prometheus + Grafana (性能监控)
- ELK Stack (日志分析)

---

## 8. 定期安全审计

### 每周检查
- [ ] 查看错误日志
- [ ] 检查异常API调用
- [ ] 监控资源使用

### 每月检查
- [ ] 更新依赖包
- [ ] 审查访问日志
- [ ] 测试备份恢复

### 每季度检查
- [ ] 安全漏洞扫描
- [ ] 密码轮换
- [ ] 权限审计

---

## 9. 应急响应

### 如果发现密钥泄露：

1. **立即撤销泄露的密钥**
   - 阿里云控制台删除API密钥
   - 生成新的密钥

2. **更新配置**
   ```bash
   # 更新环境变量
   nano server/.env
   # 重启服务
   docker-compose restart backend
   ```

3. **检查日志**
   ```bash
   # 查看是否有异常调用
   docker-compose logs backend | grep "API"
   ```

4. **通知用户**
   - 如果涉及用户数据，按法律要求通知用户

---

## 10. 合规性检查

### GDPR / 数据保护
- [ ] 用户数据加密存储
- [ ] 提供数据导出功能
- [ ] 提供数据删除功能
- [ ] 隐私政策页面

### 日志记录
- [ ] 不记录用户密码
- [ ] 不记录完整的token
- [ ] 不记录敏感个人信息

---

## 检查命令

运行以下命令进行安全检查：

```bash
# 1. 检查敏感信息
grep -r "sk-" . --exclude-dir={node_modules,.git,dist}
grep -r "postgres:postgres" . --exclude-dir={node_modules,.git,dist}

# 2. 检查文件权限
find . -name "*.env" -ls
find . -name "*.key" -ls
find . -name "*.pem" -ls

# 3. 检查依赖漏洞
cd server && pip-audit
cd web && npm audit

# 4. 运行准备脚本
chmod +x prepare_production.sh
./prepare_production.sh
```

---

**最后更新**: 2024-12-02
**下次审计**: 2024-12-09
