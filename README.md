# 招聘辅助系统

基于 Vue 3 + Django + LLM 的智能招聘辅助系统，支持人岗匹配评价和模拟面试题生成。

## 功能特性

- **人岗匹配评价**：9维度评分（技能、工作经历、项目经历、学历、专业、工作时长、学习经历、证书、年龄），输出总分、各维度原因和优化建议，雷达图可视化
- **模拟面试题生成**：基于JD + 简历 + 爬虫面经（牛客网/搜索引擎）生成完整面试方案，含面试流程、题目解析、参考答案
- **多模型支持**：DeepSeek / OpenAI / 通义千问，可在设置页切换
- **文件管理**：简历 PDF/Word 上传，自动解析提取文本

---

## 快速启动

### 环境要求

- Python 3.11+
- Node.js 18+

### 1. 后端启动

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env，填写 LLM_API_KEY
# 如需 MySQL，取消注释 DB_NAME 并填写数据库信息

# 数据库迁移（默认使用 SQLite，无需额外安装）
python manage.py migrate

# 创建管理员（可选）
python manage.py createsuperuser

# 启动服务
python manage.py runserver 0.0.0.0:8000
```

### 2. 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问：http://localhost:5173

---

## 配置说明

### `.env` 配置项（backend/.env）

```env
# LLM 配置（必填）
LLM_PROVIDER=deepseek        # deepseek | openai | qianwen
LLM_API_KEY=your_key_here   # 必填
LLM_MODEL=deepseek-chat
LLM_BASE_URL=https://api.deepseek.com

# MySQL（可选，不填则使用 SQLite）
# DB_NAME=recruit_assistant
# DB_USER=root
# DB_PASSWORD=password
# DB_HOST=127.0.0.1
# DB_PORT=3306
```

### 切换 MySQL

1. 创建数据库：`CREATE DATABASE recruit_assistant CHARACTER SET utf8mb4;`
2. 在 `.env` 中取消注释并填写 DB_NAME、DB_PASSWORD
3. 重新执行：`python manage.py migrate`

---

## 项目结构

```
recruit-assistant/
├── backend/               Django 后端
│   ├── apps/
│   │   ├── resume/        简历管理
│   │   ├── jd/            岗位JD管理
│   │   ├── matching/      人岗匹配评价（含LLM打分引擎）
│   │   ├── interview/     面试题生成（含爬虫）
│   │   └── llm/           LLM统一接口层
│   ├── config/            Django配置
│   ├── .env               环境变量（本地）
│   └── requirements.txt
└── frontend/              Vue 3 前端
    └── src/
        ├── views/         页面组件
        ├── api/           API封装
        └── router/        路由配置
```

---

## API 文档

后端启动后访问 http://localhost:8000/api/ 可查看 DRF 自动生成的接口列表。

| 路径 | 说明 |
|------|------|
| GET /api/resumes/ | 简历列表 |
| POST /api/resumes/ | 上传简历（multipart/form-data） |
| POST /api/resumes/{id}/reparse/ | 重新解析简历 |
| GET/POST /api/jds/ | JD列表/创建 |
| POST /api/matching/ | 发起人岗匹配评分 |
| GET /api/matching/{id}/ | 查看评分结果（含各维度） |
| POST /api/matching/{id}/rescore/ | 重新评分 |
| POST /api/interview/ | 生成面试方案 |
| GET /api/interview/{id}/questions_by_round/ | 按轮次获取题目 |
| GET/POST /api/llm/config/ | 查看/修改LLM配置 |
| POST /api/llm/test/ | 测试LLM连接 |
