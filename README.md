# TaskMaster AI - 智能任务管理系统

🚀 基于 mem0 AI 和现代 Web 技术栈的智能任务管理平台

## ✨ 核心特性

- 🤖 **AI智能日程规划** - 基于 Gemini 2.5 Flash 的智能任务安排和时间优化
- 🧠 **持久记忆系统** - 使用 mem0 AI 自动学习和记住用户的工作习惯与偏好
- 📊 **个性化洞察** - 基于历史数据的情绪分析和工作效率建议
- 🗄️ **向量检索** - 使用 mem0 云服务实现智能记忆搜索
- 🎯 **任务优先级管理** - 智能任务排序、截止日期管理和进度跟踪
- 📱 **现代化界面** - 基于 Next.js 15 和 React 18 的响应式设计
- 📖 **日记系统** - 永久保存的个人日记，支持心情追踪和标签管理
- 💬 **AI对话助手** - 基于记忆的个性化AI助手，提供上下文感知的建议

## 🏗️ 项目架构

### 技术栈概览
```
Frontend (Next.js 15)     ↔     Backend (FastAPI)     ↔     AI Services (mem0 + Gemini)
     │                        │                           │
React 18 + TypeScript   →   Python 3.9+         →   Google Gemini 2.5 Flash
Tailwind CSS + Radix UI       Pydantic + Uvicorn      text-embedding-004
React Query + Zustand         mem0ai v1.0.1           mem0 Cloud Vector DB
```

### 项目结构
```
TodoList/
├── backend/                    # 🐍 FastAPI 后端服务
│   ├── main.py                # 主服务器 - 32KB+ 完整API实现
│   ├── config.py              # 统一配置管理，支持环境变量
│   ├── mem0_service.py        # mem0 AI 记忆服务封装
│   ├── diary_manager.py       # 日记管理系统（8KB+）
│   ├── ai_chatbot.py          # AI对话聊天机器人
│   ├── chat_history.py        # 聊天历史管理
│   ├── utils.py               # 工具函数和响应格式化
│   ├── delete_memories.py     # 记忆管理工具
│   ├── tasks.json             # 本地任务存储
│   ├── tasks_chat_history.json # 聊天历史存储
│   └── requirements.txt       # Python依赖
├── frontend/                   # ⚛️ Next.js 15 前端应用
│   ├── app/                   # App Router 结构
│   ├── components/            # Radix UI + 自定义组件
│   ├── hooks/                 # React Hooks
│   ├── lib/                   # API客户端和工具
│   ├── public/                # 静态资源
│   ├── src/                   # 源代码（CSS等）
│   ├── dist/                  # 构建输出
│   ├── package.json           # Node.js依赖（235KB+）
│   ├── next.config.js         # Next.js配置
│   ├── tailwind.config.ts     # Tailwind CSS配置
│   └── README-MEM0-UPDATE.md  # 前端适配文档
├── start.py                   # 🚀 一键启动脚本
└── README.md                  # 📖 项目文档（本文件）
```

## 🚀 快速开始

### 📋 系统要求
- **Python**: 3.9+
- **Node.js**: 18+
- **npm**: 9+

### 1. 🔧 安装依赖

**后端依赖 (7个核心包):**
```bash
cd backend
pip install -r requirements.txt
```
主要依赖:
- `fastapi==0.104.1` - 现代Web框架
- `mem0ai==1.0.1` - AI记忆系统
- `pydantic==2.5.0` - 数据验证
- `uvicorn[standard]==0.24.0` - ASGI服务器

**前端依赖 (60+ 包):**
```bash
cd frontend
npm install
```
核心依赖:
- `next@^15.1.6` - React全栈框架
- `react@^18.3.1` - 用户界面库
- `@radix-ui/*` - 无样式组件库
- `tailwindcss@^3.4.17` - 原子CSS框架

### 2. ⚙️ 配置环境

#### 方式一：使用默认配置（推荐快速开始）
配置已内置在 `backend/config.py` 中，开箱即用：

```python
# 默认配置（无需设置）
GEMINI_API_KEY = "AIzaSyAShBvPYhIkp8-BUGEWeCoYUyRY2HkMMhA"
GEMINI_BASE_URL = "https://123asxcvh-gemini-94.deno.dev/v1"
LLM_MODEL = "gemini-2.5-flash"
EMBEDDING_MODEL = "text-embedding-004"
```

#### 方式二：自定义配置
```bash
# 创建 .env 文件
cd backend
cat > .env << EOF
GEMINI_API_KEY=your-gemini-api-key
GEMINI_BASE_URL=https://your-gemini-endpoint/v1
# SUPABASE_CONNECTION_STRING=your-supabase-connection-string  # 实际使用mem0云服务
EOF
```

### 3. 🚀 启动应用

#### 🎯 一键启动（推荐）
```bash
python start.py
```

#### 🔧 手动启动
```bash
# 终端1: 启动后端
cd backend
python main.py

# 终端2: 启动前端
cd frontend
npm run dev
```

### 4. 🌐 访问应用
- **前端界面**: http://localhost:3000
- **后端API**: http://localhost:8001
- **API文档**: http://localhost:8001/docs
- **健康检查**: http://localhost:8001/api/health

## 📊 完整API文档

### 🔧 系统端点
| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/health` | GET | 系统健康检查 |
| `/` | GET | 根路径信息 |
| `/docs` | GET | Swagger API文档 |

### 📝 任务管理端点
| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/tasks` | GET | 获取用户任务列表 |
| `/api/tasks` | POST | 创建新任务 |
| `/api/tasks/{task_id}` | PUT | 更新任务信息 |
| `/api/tasks/{task_id}/toggle` | POST | 切换任务完成状态 |
| `/api/tasks/{task_id}` | DELETE | 删除任务 |

### 🧠 记忆管理端点
| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/memories` | POST | 添加新记忆 |
| `/api/memories/search` | POST | 搜索相关记忆 |
| `/api/memories/{user_id}` | GET | 获取用户所有记忆 |
| `/api/memories/{memory_id}` | DELETE | 删除特定记忆 |

### 📖 日记管理端点
| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/diaries` | POST | 添加新日记 |
| `/api/diaries` | GET | 获取日记列表（支持分页和日期过滤） |
| `/api/diaries/{diary_id}` | GET | 获取特定日记 |
| `/api/diaries/{diary_id}` | DELETE | 删除日记 |
| `/api/diaries/statistics` | GET | 获取日记统计信息 |

### 🤖 AI功能端点
| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/ai/suggestions` | POST | 获取AI任务建议 |
| `/api/ai/chat` | POST | AI对话功能 |
| `/api/ai/chat/history` | GET | 获取对话历史 |
| `/api/ai/chat/history` | DELETE | 清空对话历史 |
| `/api/ai/daily-plan` | POST | 生成日计划 |
| `/api/ai/weekly-plan` | POST | 生成周计划 |
| `/api/ai/emotional-insights` | POST | 获取情绪洞察 |
| `/api/ai/generate-schedule` | POST | AI生成智能日程 |

## 🛠️ 核心技术详解

### 后端架构 (FastAPI + mem0)

#### 配置管理系统 (`config.py`)
```python
from config import Config

# 获取mem0配置
config = Config.get_mem0_config()

# 验证配置有效性
if Config.validate():
    print("✅ 配置验证通过")

# 获取配置摘要
summary = Config.get_summary()
```

#### mem0 AI服务 (`mem0_service.py`)
```python
from mem0_service import Mem0Service

# 初始化服务
service = Mem0Service("user_id")

# 添加记忆
service.add_memory("我喜欢早上处理重要任务", metadata={"type": "preference"})

# 搜索记忆
results = service.search_memories("工作习惯", limit=5)

# AI对话（基于记忆）
response = service.chat_with_memories("根据我的习惯，建议今天的安排", "user_id")
```

#### 日记管理器 (`diary_manager.py`)
```python
from diary_manager import get_diary_manager

diary_manager = get_diary_manager()

# 添加日记
result = diary_manager.add_diary(
    content="今天完成了重要项目，感觉很有成就感！",
    mood="happy",
    tags=["工作", "成就", "项目"]
)

# 获取今日日记
today_diaries = diary_manager.get_diaries(date_filter="2025-11-17")

# 获取统计信息
stats = diary_manager.get_diary_statistics()
```

### 前端架构 (Next.js 15 + React 18)

#### API客户端使用
```typescript
import { api, safeApiCall } from '@/lib/api-new';

// 安全的API调用
const result = await safeApiCall(
  () => api.getTasks('user123'),
  { tasks: [], count: 0 }
);

if (result.success) {
  console.log('任务列表:', result.data);
}

// AI日程生成
const schedule = await api.generateSchedule('user123', '工作习惯');
console.log(schedule.data.markdown_schedule);
```

#### 响应式组件设计
- **Radix UI**: 提供无样式、可访问的组件基础
- **Tailwind CSS**: 原子化CSS实现快速样式开发
- **React Query**: 智能数据获取和缓存管理
- **TypeScript**: 类型安全，减少运行时错误

## 💡 使用指南

### 🎯 核心功能使用

#### 1. 任务管理
```bash
# 创建任务
curl -X POST "http://localhost:8001/api/tasks?user_id=alexwood" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "学习langchain",
    "description": "学习langchain，建一个简单的chatbot，结合memory工具",
    "priority": "medium",
    "due_date": "2025-11-16"
  }'
```

#### 2. AI对话助手
```bash
# AI对话
curl -X POST "http://localhost:8001/api/ai/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "alexwood",
    "message": "根据我的任务和习惯，建议今天的工作安排"
  }'
```

#### 3. 日记管理
```bash
# 添加日记
curl -X POST "http://localhost:8001/api/diaries?user_id=alexwood" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "今天完成了重要项目，感觉很有成就感！",
    "mood": "happy",
    "tags": ["工作", "成就", "项目"]
  }'
```

### 🔧 开发工具

#### 记忆管理工具
```bash
# 删除所有记忆
python backend/delete_memories.py all alexwood

# 删除测试记忆
python backend/delete_memories.py test alexwood

# 根据关键词删除
python backend/delete_memories.py query "工作习惯" alexwood
```

#### 连接测试
```bash
# 测试后端连接
cd frontend && node test-backend-connection.js

# 预期输出
✅ 根路径正常
✅ 健康检查正常
✅ 任务获取正常
✅ AI日程生成正常
🎉 后端连接测试完成！
```

## 🎨 用户界面功能

### 📋 任务管理
- ✅ **智能创建**: 快速添加任务，支持标题、描述、优先级、截止日期
- 🔄 **状态管理**: 一键切换完成状态，实时同步到AI记忆
- ✏️ **编辑功能**: 支持任务信息更新和删除
- 🎯 **优先级排序**: 高、中、低优先级智能排序

### 🤖 AI智能功能
- 📅 **日程生成**: 基于历史习惯的智能日程规划
- 💬 **对话助手**: 上下文感知的AI对话，提供个性化建议
- 📊 **情绪洞察**: 基于日记和任务数据的情绪分析
- 🎯 **智能建议**: 根据用户模式提供工作优化建议

### 📖 日记系统
- 📝 **多格式支持**: 文本记录 + 心情选择 + 标签分类
- 😊 **7种心情**: 开心、平静、难过、兴奋、焦虑、感恩、疲惫
- 🏷️ **智能标签**: 自定义标签系统，便于分类管理
- 📈 **统计分析**: 日记数量、心情分布、活跃度统计
- 📱 **可展开界面**: 页面底部优雅的日记展示区域

### 👤 用户画像
- ⚙️ **工作偏好**: 记录工作习惯和偏好设置
- 🎯 **兴趣管理**: 个人兴趣爱好记录
- 💡 **价值观设定**: 个人价值观和目标管理
- 📊 **个性化建议**: 基于画像的精准AI服务

## 🛠️ 技术栈详解

### 后端技术栈
| 技术 | 版本 | 用途 |
|------|------|------|
| **FastAPI** | 0.104.1 | 高性能异步Web框架 |
| **mem0ai** | 1.0.1 | AI记忆和向量搜索 |
| **Pydantic** | 2.5.0 | 数据验证和序列化 |
| **Uvicorn** | 0.24.0 | ASGI服务器 |
| **OpenAI** | 1.3.0 | Gemini API兼容层 |
| **psutil** | 5.9.0 | 系统监控工具 |

### 前端技术栈
| 技术 | 版本 | 用途 |
|------|------|------|
| **Next.js** | 15.1.6 | React全栈框架 |
| **React** | 18.3.1 | 用户界面库 |
| **TypeScript** | 5.8.3 | 类型安全开发 |
| **Tailwind CSS** | 3.4.17 | 原子化CSS框架 |
| **Radix UI** | ^1.x | 无样式组件库 |
| **React Query** | 5.83.0 | 服务器状态管理 |
| **React Hook Form** | 7.61.1 | 表单状态管理 |

### AI和存储技术
| 技术 | 用途 |
|------|------|
| **Gemini 2.5 Flash** | 大语言模型，提供智能对话和推理 |
| **text-embedding-004** | 文本嵌入模型，支持向量搜索 |
| **mem0 Cloud** | 向量数据库，存储和搜索记忆向量 |
| **mem0** | AI记忆管理框架，提供持久化记忆能力 |

## 🧠 mem0 AI集成详解

### 🔄 记忆系统架构
```
用户输入 → 文本嵌入 → 向量存储(mem0 Cloud) → 智能检索 → 个性化响应
    ↓           ↓              ↓              ↓           ↓
任务/对话   embedding-004   向量数据库   相似度搜索   Gemini 2.5 Flash
```

### 📊 记忆类型
| 类型 | 存储方式 | 用途 | 示例 |
|------|----------|------|------|
| **任务记忆** | 自动同步 | 任务执行模式 | "用户习惯早上处理高优先级任务" |
| **用户偏好** | 手动/自动 | 个性化服务 | "喜欢安静的工作环境" |
| **对话记忆** | 自动保存 | 上下文理解 | 昨天讨论的项目进展 |
| **情绪记忆** | 日记分析 | 情绪洞察 | "周一情绪较低，需要鼓励" |

### 🔧 AI服务配置
```python
# mem0 配置 (backend/config.py)
# 实际使用 mem0 云服务，通过 MemoryClient 连接
from mem0 import MemoryClient

config = {
    "api_key": "m0-nAtG7tlM5z0xgFJBjqzW2QfZSfmJ2Vy5X02ILFXY",
    "org_id": "org_uMck3frApjzDIRNWWTDonpG1P0uCTwR4Zssww1N1",
    "project_id": "proj_iMUa6EaxDqfRXM8IrRw1LlWuU3ZRjZ0SEjAbpChP"
}

# 使用方式
client = MemoryClient(
    api_key=config["api_key"],
    org_id=config["org_id"],
    project_id=config["project_id"]
)
```

## 🎯 特色功能演示

### 📅 AI日程规划流程
1. **输入任务**: "完成财务分析作业，周三要完成"
2. **记忆检索**: AI搜索相关历史记忆
3. **习惯分析**: 识别用户工作模式（如：喜欢晚上处理学术任务）
4. **智能排程**: 生成个性化时间安排
5. **优化建议**: 提供工作效率提升建议

### 💬 AI对话示例
```
用户: 根据我的任务和习惯，建议今天的工作安排

AI: 基于你的记忆分析，我发现你：
✅ 习惯早上9-11点处理高优先级任务
✅ 下午适合创意性和讨论性工作
✅ 晚上效率较高，适合学习

建议安排：
🌅 9:00-11:00 财务分析作业（高优先级）
🌤️ 14:00-16:00 项目沟通和会议
🌙 20:00-22:00 学习langchain（符合你的学习习惯）
```

### 📊 数据存储设计
```
backend/
├── tasks.json              # 任务数据（本地存储）
├── tasks_chat_history.json # 对话历史
└── diary.json              # 日记数据（永久存储）

mem0 Cloud (云端)
├── memories storage        # 向量记忆存储
├── embeddings             # 文本嵌入向量
└── metadata               # 记忆元数据
```

## 🚨 故障排除指南

### 🔧 常见问题解决

#### ❌ mem0服务未初始化
**症状**: 控制台显示 "Mem0 service not initialized"
**解决方案**:
```bash
# 1. 检查API密钥配置
cd backend && python -c "from config import Config; print(Config.validate())"

# 2. 验证网络连接
curl -H "Authorization: Bearer $GEMINI_API_KEY" \
     "https://123asxcvh-gemini-94.deno.dev/v1/models"

# 3. 重新启动服务
python main.py
```

#### ❌ 前端连接失败
**症状**: "Connection refused" 或网络错误
**解决方案**:
```bash
# 1. 确认后端运行状态
curl http://localhost:8001/api/health

# 2. 检查端口占用
lsof -i :8001

# 3. 重新启动前端
cd frontend && npm run dev
```

#### ❌ AI对话无响应
**症状**: AI助手不回复或返回错误
**解决方案**:
- 检查网络连接
- 确认API配额是否充足
- 查看浏览器控制台错误信息
- 验证后端日志中的错误详情

#### ❌ 日记保存失败
**症状**: 日记无法保存到本地
**解决方案**:
```bash
# 1. 检查文件权限
ls -la backend/diary.json

# 2. 确认目录可写
touch backend/test_write.txt && rm backend/test_write.txt

# 3. 重新生成日记文件
cd backend && python -c "
from diary_manager import get_diary_manager
dm = get_diary_manager()
print('Diary manager initialized:', dm)
"
```

### 🛠️ 调试工具

#### 后端调试
```bash
# 启用详细日志
cd backend
DEBUG=true python main.py

# 测试API端点
python -c "
import requests
print('Health:', requests.get('http://localhost:8001/api/health').json())
print('Tasks:', requests.get('http://localhost:8001/api/tasks?user_id=test').json())
"
```

#### 前端调试
```bash
# 检查构建状态
cd frontend
npm run build

# 测试API连接
node test-backend-connection.js
```

### 📋 性能优化建议

#### 后端优化
- 使用异步数据库连接池
- 实现API响应缓存
- 配置适当的超时时间

#### 前端优化
- 启用React Query缓存
- 使用代码分割减少包体积
- 实现无限滚动加载大量数据

## 📈 项目统计

### 📊 代码量统计
- **后端代码**: ~50KB+ Python代码，7个核心模块
- **前端代码**: ~60+ 组件，235KB+ 依赖包
- **API端点**: 20+ RESTful API接口
- **功能特性**: 15+ 核心功能模块

### 🎯 开发进度
- ✅ **基础任务管理**: 100% 完成
- ✅ **mem0 AI集成**: 100% 完成
- ✅ **日记系统**: 100% 完成
- ✅ **AI对话助手**: 100% 完成
- ✅ **用户界面**: 100% 完成
- 🚧 **移动端优化**: 进行中
- 📋 **性能优化**: 计划中

## 🤝 贡献指南

### 📝 开发规范
1. **代码风格**: 遵循PEP 8 (Python) 和 ESLint (TypeScript)
2. **提交信息**: 使用语义化提交信息
3. **分支策略**: feature/功能名, bugfix/修复名
4. **测试覆盖**: 新功能需要包含测试用例

### 🎯 贡献方向
- 🎨 **UI/UX改进**: 界面设计和用户体验优化
- 🚀 **性能优化**: 后端响应速度和前端加载性能
- 📱 **移动端适配**: 响应式设计和移动端交互
- 🧠 **AI功能增强**: 更智能的个性化推荐
- 📊 **数据分析**: 工作效率统计和可视化

## 📄 许可证

本项目采用 **Apache 2.0 许可证** - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- **[mem0](https://docs.mem0.ai)** - 提供强大的AI记忆框架和云服务
- **[Google Gemini](https://ai.google.dev/)** - 提供先进的大语言模型
- **[FastAPI](https://fastapi.tiangolo.com/)** - 提供高性能Web框架
- **[Next.js](https://nextjs.org/)** - 提供全栈React框架

---

<div align="center">

**🌟 TaskMaster AI - 让AI成为你的智能助手**

**项目状态**: ✅ 生产就绪 | 📚 文档完整 | 🧪 测试通过

**最后更新**: 2025-11-17 | **版本**: v2.0.0

[开始使用](#-快速开始) • [查看API文档](#-完整api文档) • [报告问题](https://github.com/your-repo/issues)

</div>
