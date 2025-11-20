#!/usr/bin/env python3
"""
TaskMaster AI 后端服务器 - 简化版本
专注于任务管理和AI日程生成
"""

import os
import json
import logging
import asyncio
import threading
import uuid
from datetime import datetime
from typing import List, Dict, Optional
from enum import Enum

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError as e:
    logging.warning(f"OpenAI库未安装: {e}")
    OPENAI_AVAILABLE = False

# 导入配置和工具
from config import Config
from utils import success_response
from chat_history import ChatHistoryManager
from mem0_service import get_mem0_service
from diary_manager import get_diary_manager

# 异步任务状态枚举
class TaskStatus(str, Enum):
    PENDING = "pending"      # 等待中
    RUNNING = "running"      # 执行中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"        # 失败
    CANCELLED = "cancelled"  # 已取消

# 异步任务信息类
class AsyncTaskInfo:
    def __init__(self, task_id: str, task_type: str, data: dict, user_id: str):
        self.task_id = task_id
        self.task_type = task_type
        self.data = data
        self.user_id = user_id
        self.status = TaskStatus.PENDING
        self.progress = 0.0
        self.result = None
        self.error = None
        self.created_at = datetime.now()
        self.started_at = None
        self.completed_at = None
        self.task = None  # asyncio.Task reference

    def to_dict(self):
        return {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "status": self.status,
            "progress": self.progress,
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }

# 统一的服务
mem0_service = get_mem0_service()
diary_manager = get_diary_manager()
MEM0_AVAILABLE = True

logger = logging.getLogger(__name__)

# ========== Pydantic 模型 ==========

class Task(BaseModel):
    """任务模型"""
    id: str
    name: str
    description: str = ""
    priority: str = "medium"
    due_date: Optional[str] = None
    completed: bool = False
    status: str = "pending"
    created_at: str
    updated_at: str
    user_id: str = "alexwood"
  
class AddTaskRequest(BaseModel):
    """添加任务请求"""
    name: str
    description: str = ""
    priority: str = "medium"
    due_date: Optional[str] = None

class UpdateTaskRequest(BaseModel):
    """更新任务请求"""
    name: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[str] = None
    status: Optional[str] = None

class MemoryRequest(BaseModel):
    """记忆请求"""
    user_id: str = "alexwood"
    content: str
    category: str = "general"
    metadata: Optional[Dict] = None

class SearchMemoryRequest(BaseModel):
    """搜索记忆请求"""
    user_id: str = "alexwood"
    query: str
    limit: int = 10
    threshold: float = 0.5

class ScheduleRequest(BaseModel):
    """日程生成请求"""
    user_id: str = "alexwood"
    query: str = ""

class ChatRequest(BaseModel):
    """AI对话请求"""
    message: str
    user_id: str = "alexwood"

class ChatResponse(BaseModel):
    """AI对话响应"""
    response: str
    memories_used: int = 0
    timestamp: str

class ChatMessage(BaseModel):
    """聊天消息"""
    id: str
    type: str
    content: str
    timestamp: str
    memories_used: Optional[int] = None

class ChatHistoryRequest(BaseModel):
    """聊天历史请求"""
    user_id: str = "alexwood"
    limit: int = 50

class ChatStatistics(BaseModel):
    """聊天统计"""
    total_messages: int
    user_messages: int
    assistant_messages: int
    last_activity: Optional[str] = None
    first_chat: Optional[str] = None

# 日记相关模型
class DiaryEntry(BaseModel):
    """日记条目"""
    id: str
    content: str
    mood: str = "neutral"
    tags: List[str] = []
    created_at: str
    date: str

class AddDiaryRequest(BaseModel):
    """添加日记请求"""
    content: str
    mood: str = "neutral"
    tags: List[str] = []

class DiaryStatistics(BaseModel):
    """日记统计"""
    total_count: int
    mood_distribution: Dict[str, int]
    recent_7_days: int
    last_updated: Optional[str] = None

# 异步任务相关模型
class AsyncTaskRequest(BaseModel):
    """异步任务请求"""
    task_type: str  # 任务类型，如 "ai_schedule"
    data: dict = {}  # 任务数据
    user_id: str = "alexwood"

class TaskStatusResponse(BaseModel):
    """任务状态响应"""
    task_id: str
    task_type: str
    status: str
    progress: float = 0.0
    result: Optional[dict] = None
    error: Optional[str] = None
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

class AsyncScheduleRequest(BaseModel):
    """异步日程生成请求"""
    query: str = ""
    user_id: str = "alexwood"

# ========== 任务管理器 ==========

class TaskManager:
    """简化的任务管理器（支持异步任务）"""

    def __init__(self):
        self.tasks_file = Config.TASKS_FILE
        self.tasks = self.load_tasks()
        # 异步任务管理
        self.async_tasks = {}  # task_id -> AsyncTaskInfo
        self._running_tasks = {}  # task_id -> asyncio.Task

    def load_tasks(self) -> List[Dict]:
        """加载任务"""
        if os.path.exists(self.tasks_file):
            try:
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载任务失败: {e}")
                return []
        return []

    def save_tasks(self) -> None:
        """保存任务"""
        try:
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"保存任务失败: {e}")

    async def _sync_to_mem0(self, operation: str, task: Dict, user_id: str) -> None:
        """异步同步任务到Mem0"""
        if not MEM0_AVAILABLE:
            return

        task_name = task.get('name', '')
        task_id = task.get('id')

        # 删除操作
        if operation in ["toggle", "delete"]:
            await self._delete_task_memories(task_id, user_id)
            if operation == "delete":
                return

        # 构建内容和元数据
        if operation == "add":
            content = f"任务: {task_name}"
            if task.get('description'):
                content += f" - {task['description']}"
            content += f" (优先级: {task.get('priority', 'medium')}, 状态: {task.get('status', 'pending')})"
            metadata = {'type': 'task', 'task_id': task_id, 'status': task.get('status', 'pending')}
        else:  # toggle
            status_text = "已完成" if task.get('completed') else "待处理"
            content = f"任务状态更新: {task_name} - {status_text}"
            metadata = {'type': 'task', 'task_id': task_id, 'status': 'completed' if task.get('completed') else 'pending'}

        # 添加到记忆
        mem0_service.add_memory(content, user_id, metadata)

    
    async def _delete_task_memories(self, task_id: str, user_id: str) -> int:
        """删除指定任务的所有记忆"""
        deleted_count = 0
        try:
            all_memories = mem0_service.get_all_memories(user_id)
            for memory in all_memories:
                if ((memory.metadata.get('type') == 'task' and memory.metadata.get('task_id') == task_id) or
                    f"task_id:{task_id}" in memory.memory) and memory.id:
                    if mem0_service.delete_memory(memory.id):
                        deleted_count += 1
        except Exception as e:
            logger.error(f"删除任务记忆失败: {e}")

        return deleted_count

    def add_task(self, request: AddTaskRequest, user_id: str) -> Dict:
        """添加任务"""
        now = datetime.now()
        current_time = now.isoformat()
        current_date = now.strftime('%Y-%m-%d')

        new_task = {
            'id': f"task-{int(now.timestamp() * 1000)}",
            'name': request.name,
            'description': request.description,
            'priority': request.priority,
            'due_date': request.due_date or current_date,
                        'completed': False,
            'status': 'pending',
            'created_at': current_time,
            'updated_at': current_time,
            'user_id': user_id
        }

        self.tasks.append(new_task)
        self.save_tasks()

        # 异步同步到Mem0
        threading.Thread(
            target=lambda: asyncio.run(self._sync_to_mem0("add", new_task, user_id)),
            daemon=True
        ).start()

        return new_task

    def get_tasks(self, user_id: str) -> List[Dict]:
        """获取用户任务"""
        return [task for task in self.tasks if task.get('user_id') == user_id]

    def toggle_task(self, task_id: str, user_id: str) -> Optional[Dict]:
        """切换任务状态"""
        task = next((t for t in self.tasks if t['id'] == task_id and t.get('user_id') == user_id), None)
        if not task:
            return None

        was_completed = task.get('completed', False)
        task['completed'] = not was_completed
        task['status'] = 'completed' if task['completed'] else 'pending'
        task['updated_at'] = datetime.now().isoformat()

        # 简化完成时间处理
        if task['completed'] and not was_completed:
            task['completed_at'] = task['updated_at']
        elif not task['completed']:
            task.pop('completed_at', None)

        self.save_tasks()

        # 异步同步到Mem0
        threading.Thread(
            target=lambda: asyncio.run(self._sync_to_mem0("toggle", task, user_id)),
            daemon=True
        ).start()

        return task

    def update_task(self, task_id: str, user_id: str, request: UpdateTaskRequest) -> Optional[Dict]:
        """更新任务"""
        for task in self.tasks:
            if task['id'] == task_id and task.get('user_id') == user_id:
                # 记录更新前的状态
                old_task = task.copy()

                # 更新字段（只更新提供的字段）
                if request.name is not None:
                    task['name'] = request.name.strip()
                if request.description is not None:
                    task['description'] = request.description.strip()
                if request.priority is not None:
                    task['priority'] = request.priority
                if request.due_date is not None:
                    task['due_date'] = request.due_date
                if request.status is not None:
                    task['status'] = request.status
                    # 如果状态是completed，设置completed为True
                    task['completed'] = (request.status == 'completed')
                    if task['completed'] and not old_task.get('completed', False):
                        task['completed_at'] = datetime.now().isoformat()
                    elif not task['completed'] and old_task.get('completed', False):
                        task.pop('completed_at', None)

                task['updated_at'] = datetime.now().isoformat()
                self.save_tasks()

                # 异步同步到Mem0（在后台线程中执行）
                def sync_task():
                    try:
                        # 异步添加任务记忆到Mem0
                        task_name = task.get('name', '')
                        task_desc = task.get('description', '')
                        priority = task.get('priority', 'medium')
                        status = task.get('status', 'pending')

                        content = f"任务更新: {task_name}"
                        if task_desc:
                            content += f" - {task_desc}"
                        content += f" (优先级: {priority}, 状态: {status})"

                        metadata = {
                            'type': 'task',
                            'task_id': task.get('id'),
                            'task_name': task_name,
                            'priority': priority,
                            'status': status,
                            'updated_at': task.get('updated_at'),
                            'category': 'task_management',
                            'action': 'updated'
                        }

                        success = mem0_service.add_memory(content, user_id, metadata)
                        if success:
                            logger.info(f"任务更新记忆添加成功: {task_name}")
                        else:
                            logger.warning(f"任务更新记忆添加失败: {task_name}")
                    except Exception as e:
                        logger.error(f"异步同步任务到Mem0失败: {e}")

                threading.Thread(target=sync_task, daemon=True).start()

                return task
        return None

    def delete_task(self, task_id: str, user_id: str) -> bool:
        """删除任务"""
        task = next((t for t in self.tasks if t['id'] == task_id and t.get('user_id') == user_id), None)
        if not task:
            return False

        self.tasks.remove(task)
        self.save_tasks()

        # 异步同步到Mem0
        threading.Thread(
            target=lambda: asyncio.run(self._sync_to_mem0("delete", task, user_id)),
            daemon=True
        ).start()

        return True

    # ========== 异步任务管理方法 ==========

    async def submit_async_task(self, task_type: str, data: dict, user_id: str = "alexwood") -> str:
        """提交异步任务"""
        task_id = str(uuid.uuid4())
        task_info = AsyncTaskInfo(task_id, task_type, data, user_id)
        self.async_tasks[task_id] = task_info

        # 异步执行任务
        if task_type == "ai_schedule":
            task_info.task = asyncio.create_task(self._execute_ai_schedule(task_id, data, user_id))
        elif task_type == "ai_chat":
            task_info.task = asyncio.create_task(self._execute_ai_chat(task_id, data, user_id))

        logger.info(f"异步任务已提交: {task_id}, 类型: {task_type}, 用户: {user_id}")
        return task_id

    async def get_task_status(self, task_id: str) -> Optional[dict]:
        """获取任务状态"""
        if task_id in self.async_tasks:
            return self.async_tasks[task_id].to_dict()
        return None

    async def cancel_task(self, task_id: str) -> bool:
        """取消任务"""
        if task_id in self.async_tasks:
            task_info = self.async_tasks[task_id]
            if task_info.task and not task_info.task.done():
                task_info.task.cancel()
                task_info.status = TaskStatus.CANCELLED
                task_info.completed_at = datetime.now()
                logger.info(f"任务已取消: {task_id}")
                return True
        return False

    async def _execute_ai_schedule(self, task_id: str, data: dict, user_id: str):
        """执行AI日程生成任务"""
        task_info = self.async_tasks[task_id]

        task_info.status = TaskStatus.RUNNING
        task_info.started_at = datetime.now()
        task_info.progress = 0.1

        # 构建用户消息
        current_date = datetime.now().strftime("%Y年%m月%d日")
        current_weekday = datetime.now().strftime("%A")

        # 获取待办事项 - 直接从任务管理器获取当前任务
        pending_tasks = []
        user_tasks = task_manager.get_user_tasks(user_id)

        for task in user_tasks:
            if not task.completed:  # 只获取未完成的任务
                pending_tasks.append({
                    "name": task.name,
                    "memory": task.name,  # 使用任务名称作为记忆内容
                    "priority": task.priority,
                    "task_id": task.id,
                    "description": task.description or ""
                })

        # 如果没有待办事项，直接完成
        if not pending_tasks:
            task_info.progress = 1.0
            task_info.status = TaskStatus.COMPLETED
            task_info.completed_at = datetime.now()
            task_info.result = {
                "schedule": "",
                "insights": "暂无待办事项，请先添加一些任务。",
                "markdown_schedule": "## 📋 今日日程\n\n暂无待办事项，请先添加一些任务。",
                "recommendation": "暂无待办事项，请先添加一些任务。",
                "memories_used": 0,
                "tasks_count": 0
            }
            return

        task_info.progress = 0.3

        # 构建任务列表
        tasks_markdown = "## **我的待办事项**\n\n"
        for task in pending_tasks:
            task_name = task["name"]
            task_description = task.get("description", "")
            priority = task["priority"]
            priority_text = {"high": "高优先级", "medium": "中优先级", "low": "低优先级"}.get(priority, "普通优先级")
            tasks_markdown += f"- **{task_name}** ({priority_text})"

            if task_description:
                tasks_markdown += f"\n  - {task_description}"
            tasks_markdown += "\n"

        task_info.progress = 0.5

        # 构建完整用户消息
        user_message = f"""今天是{current_date}（{current_weekday}），请作为我的智能助手，为今天制定个性化的日程安排。

{tasks_markdown}

请根据我的习惯、偏好和工作模式（从我的记忆中获取相关信息），为以上待办事项制定一份详细的时间安排。

**输出格式要求：**
请使用以下Markdown格式输出，包含清晰的时间安排和建议：

# **今日智能日程安排**

## **上午安排（8:00 - 12:00）**
### **8:00 - 9:00 - 晨间准备**
- **任务名称** (优先级)
  - ① 3 min 冷水洗脸 → 心理锚点"我清醒了"
  - ② 10 min 阳台拉伸+深蹲（激活多巴胺，给大脑"运动红包"）
  - ③ 7 min 空腹喝温水+回想关键考点 → 让大脑提前预热主题
  - 相关建议

### **9:00 - 11:00 - 高效工作时间**
- **重要任务** (高优先级)
  - **预期目标**: 完成项目初稿
  - **工作方式**: 专注模式，避免干扰
  - **执行步骤**:
    - 第一步：收集资料和数据
    - 第二步：制定大纲和结构
    - 第三步：撰写核心内容
  - **休息安排**: 每小时休息5分钟

### **11:00 - 12:00 - 整理与规划**
- **次要任务** (中优先级)
  - ①检查邮件和消息
  - ②制定下午工作计划
  - ③整理工作区域

## **下午安排（13:00 - 18:00）**
### **13:00 - 14:00 - 午餐休息**
- **休息恢复**
  - 营养午餐搭配
  - 饭后散步10分钟
  - 听轻音乐放松

### **14:00 - 16:00 - 创意工作时间**
- **主要任务** (高优先级)
  - **创作环境**: 安静空间，避免打扰
  - **工具准备**:
    - 打开相关软件和资料
    - 准备记录工具
  - **执行计划**:
    - 头脑风暴阶段
    - 草稿创作阶段
    - 修改完善阶段

### **16:00 - 17:00 - 学习提升**
- **次要任务** (低优先级)
  - 阅读行业资讯
  - 学习新技能
  - 整理学习笔记

## **晚间安排（19:00 - 22:00）**
### **19:00 - 20:00 - 晚餐时间**
- **营养搭配**: 均衡饮食
- **用餐节奏**: 细嚼慢咽
- **餐后活动**: 轻松交谈

### **20:00 - 21:00 - 个人发展**
- **技能提升**:
  - 阅读专业书籍
  - 观看教学视频
  - 练习相关知识

### **21:00 - 22:00 - 休息准备**
- **睡前准备**:
  - 洗漱护肤
  - 准备明日衣物
  - 冥想放松

## **个性化建议**
- **工作效率提升**: 根据你的记忆分析，建议...
  - 最佳专注时段：上午9-11点
  - 创意思维时段：下午2-4点
  - 休息频率：每90分钟休息15分钟
- **健康管理**:
  - 定时起身活动
  - 保持充足水分
  - 眼部放松训练
- **任务优化**:
  - 高优先级任务安排在高效时段
  - 使用番茄工作法提升专注度
  - 建立任务完成仪式感

---

**注意事项：**
1. 直接输出Markdown格式的内容，不要包装在代码块中（不要用```markdown```包围）
2. 使用标准的**粗体**、*斜体*、列表等Markdown格式语法
3. **所有标题都必须加粗且突出显示**：
   - 一级标题：使用 `# **标题内容**` 格式
   - 二级标题：使用 `## **标题内容**` 格式
   - 三级标题：使用 `### **标题内容**` 格式
   - 标题是重要内容，必须加粗以突出显示
4. 重要信息使用子列表缩进格式（两个空格缩进）
5. 根据个人记忆提供个性化建议
6. 合理安排休息时间，避免过度疲劳
7. 考虑任务的重要性和紧急程度
8. 确保每个时间段都有具体的可执行步骤
9. 输出内容必须是完整的、可直接渲染的Markdown文档格式
10. 确保所有标题都严格按照示例格式加粗显示
11. 有多件事情时，使用①②③等数字序号对事情处理顺序进行排序

{data.get('query', '')}"""

        task_info.progress = 0.7

        # 调用AI生成日程
        result = mem0_service.chat_with_memories(user_message, user_id, save_conversation=False)

        task_info.progress = 0.9

        ai_response = result["response"]
        memories_used_count = result["memories_used"]

        # 保存日程到本地文件
        schedule_file_path = "/Users/alexwood/Desktop/python/网页App/TodoList/backend/schedule.md"
        current_datetime = datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")

        schedule_content = f"""# 📅 AI智能日程安排

**生成时间**: {current_datetime}
**用户**: {user_id}
**基于记忆数量**: {memories_used_count}条
**待办事项数量**: {len(pending_tasks)}个

---

{ai_response}

---

*🤖 由TaskMaster AI基于您的个人习惯和偏好生成*
"""

        with open(schedule_file_path, 'w', encoding='utf-8') as f:
            f.write(schedule_content)

        # 从文件读取完整的日程内容
        with open(schedule_file_path, 'r', encoding='utf-8') as f:
            schedule_content = f.read()

        task_info.result = {
            "schedule": schedule_content,
            "insights": ai_response,
            "markdown_schedule": schedule_content,
            "recommendation": ai_response,
            "memories_used": memories_used_count,
            "tasks_count": len(pending_tasks),
            "file_saved": True
        }
        task_info.status = TaskStatus.COMPLETED
        task_info.progress = 1.0
        task_info.completed_at = datetime.now()

    async def _execute_ai_chat(self, task_id: str, data: dict, user_id: str):
        """执行AI聊天任务"""
        task_info = self.async_tasks[task_id]

        task_info.status = TaskStatus.RUNNING
        task_info.started_at = datetime.now()
        task_info.progress = 0.2

        message = data.get('message', '')

        task_info.progress = 0.5

        # 调用AI对话
        result = mem0_service.chat_with_memories(message, user_id)

        task_info.progress = 0.8

        # 保存到历史记录
        user_message = {
            "type": "user",
            "content": message,
            "timestamp": datetime.now().isoformat()
        }
        chat_history_manager.add_chat_message(user_id, user_message)

        assistant_message = {
            "type": "assistant",
            "content": result["response"],
            "timestamp": result["timestamp"],
            "memories_used": result["memories_used"]
        }
        chat_history_manager.add_chat_message(user_id, assistant_message)

        task_info.progress = 1.0
        task_info.status = TaskStatus.COMPLETED
        task_info.completed_at = datetime.now()
        task_info.result = {
            "response": result["response"],
            "memories_used": result["memories_used"],
            "timestamp": result["timestamp"]
        }

# ========== FastAPI 应用 ==========

app = FastAPI(title="TaskMaster AI", description="智能任务管理系统", version="1.0")

# CORS中间件 - 使用安全的配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=Config.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# 简化版本：不添加额外的中间件

# 创建服务实例
task_manager = TaskManager()
chat_history_manager = ChatHistoryManager()

# ========== API 路由 ==========

@app.get("/")
async def root():
    """根路径"""
    return success_response({
        "message": "TaskMaster AI Backend is running",
        "version": "1.0"
    })

@app.get("/api/health")
async def health_check():
    """健康检查"""
    return success_response({
        "status": "healthy",
        "mem0_available": MEM0_AVAILABLE,
        "openai_available": OPENAI_AVAILABLE,
        "tasks_count": len(task_manager.tasks)
    })

@app.post("/api/tasks")
async def create_task(
    request: AddTaskRequest,
    user_id: str = Query(default="alexwood", description="用户ID")
):
    """创建任务"""
    try:
        task = task_manager.add_task(request, user_id)
        return success_response({"task": task}, "任务创建成功")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/tasks")
async def get_tasks(user_id: str = Query(default="alexwood")):
    """获取任务列表"""
    tasks = task_manager.get_tasks(user_id)
    return success_response({"tasks": tasks, "count": len(tasks)})

@app.put("/api/tasks/{task_id}")
async def update_task(
    task_id: str,
    request: UpdateTaskRequest,
    user_id: str = Query(default="alexwood", description="用户ID")
):
    """更新任务"""
    try:
        task = task_manager.update_task(task_id, user_id, request)
        if task:
            return success_response({"task": task}, "任务更新成功")
        else:
            raise HTTPException(status_code=404, detail="任务未找到")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/tasks/{task_id}/toggle")
async def toggle_task(
    task_id: str,
    user_id: str = Query(default="alexwood", description="用户ID")
):
    """切换任务状态"""
    try:
        task = task_manager.toggle_task(task_id, user_id)
        if task:
            return success_response({"task": task}, "任务状态已更新")
        else:
            raise HTTPException(status_code=404, detail="任务未找到")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/tasks/{task_id}")
async def delete_task(
    task_id: str,
    user_id: str = Query(default="alexwood", description="用户ID")
):
    """删除任务"""
    try:
        success = task_manager.delete_task(task_id, user_id)
        if success:
            return success_response(None, "任务删除成功")
        else:
            raise HTTPException(status_code=404, detail="任务未找到")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ========== Memory API 路由 ==========

@app.get("/api/memories")
async def get_memories(
    user_id: str = Query(default="alexwood", description="用户ID")
):
    """获取用户所有记忆"""
    try:
        if not MEM0_AVAILABLE:
            return success_response({
                "recent_memories": [],
                "count": 0,
                "collection_name": f"user_{user_id}_memories"
            }, "记忆服务不可用")

        # 使用统一服务获取记忆
        memories = mem0_service.get_all_memories(user_id)
        memory_dicts = [
            {
                "id": memory.id,
                "memory": memory.memory,
                "metadata": memory.metadata,
                "score": memory.score,
                "created_at": memory.created_at
            }
            for memory in memories
        ]

        return success_response({
            "recent_memories": memory_dicts,
            "count": len(memory_dicts),
            "collection_name": f"user_{user_id}_memories"
        }, "记忆获取成功")

    except Exception as e:
        logger.error(f"获取记忆失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/memories")
async def add_memory(
    request: MemoryRequest,
    user_id: str = Query(default="alexwood", description="用户ID")
):
    """添加新记忆"""
    try:
        if not MEM0_AVAILABLE:
            raise HTTPException(status_code=503, detail="记忆服务不可用")

        metadata = request.metadata or {}
        metadata.update({
            "category": request.category,
            "created_at": datetime.now().isoformat(),
            "source": "web_app"
        })

        success = mem0_service.add_memory(request.content, user_id, metadata)

        if success:
            return success_response({
                "memory_id": f"mem_{int(datetime.now().timestamp() * 1000)}",
                "message": "记忆添加成功"
            }, "记忆添加成功")
        else:
            raise HTTPException(status_code=500, detail="添加记忆失败")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"添加记忆失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/memories/search")
async def search_memories(request: SearchMemoryRequest):
    """搜索记忆"""
    try:
        if not MEM0_AVAILABLE:
            return success_response({
                "results": [],
                "count": 0,
                "user_id": request.user_id
            }, "记忆服务不可用")

        # 使用统一服务搜索记忆
        memories = mem0_service.search_memories(request.query, request.user_id, request.limit)

        # 过滤结果基于阈值
        filtered_results = []
        for memory in memories:
            memory_score = memory.score
            if memory_score >= request.threshold:
                memory_dict = {
                    "id": memory.id,
                    "memory": memory.memory,
                    "metadata": memory.metadata,
                    "score": memory.score,
                    "created_at": memory.created_at
                }
                filtered_results.append(memory_dict)

        return success_response({
            "results": filtered_results,
            "count": len(filtered_results),
            "user_id": request.user_id
        }, "记忆搜索成功")

    except Exception as e:
        logger.error(f"搜索记忆失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/memories/{memory_id}")
async def update_memory(
    memory_id: str,
    text: str = Query(..., description="新的记忆内容"),
    metadata: Optional[str] = Query(None, description="元数据JSON字符串"),
    user_id: str = Query(default="alexwood", description="用户ID")
):
    """更新指定记忆"""
    try:
        if not MEM0_AVAILABLE:
            raise HTTPException(status_code=503, detail="记忆服务不可用")

        # 解析元数据
        parsed_metadata = {}
        if metadata:
            try:
                parsed_metadata = json.loads(metadata)
            except json.JSONDecodeError:
                raise HTTPException(status_code=400, detail="元数据格式错误，请提供有效的JSON")

        success = mem0_service.update_memory(memory_id, text, parsed_metadata)
        if success:
            return success_response({
                "memory_id": memory_id,
                "text": text,
                "metadata": parsed_metadata
            }, "记忆更新成功")
        else:
            raise HTTPException(status_code=500, detail="记忆更新失败")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新记忆失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/memories/{memory_id}")
async def delete_memory(memory_id: str, user_id: str = Query(default="alexwood", description="用户ID")):
    """删除指定记忆"""
    try:
        if not MEM0_AVAILABLE:
            raise HTTPException(status_code=503, detail="记忆服务不可用")

        success = mem0_service.delete_memory(memory_id)
        if success:
            return success_response({"memory_id": memory_id}, "记忆删除成功")
        else:
            # 如果删除失败，检查是否是记忆不存在的错误
            error_msg = "记忆删除失败"
            raise HTTPException(status_code=500, detail=error_msg)

    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        # 如果是记忆不存在的错误，返回成功状态（记忆已经删除了）
        if "not found" in error_msg.lower() or "404" in error_msg:
            logger.warning(f"尝试删除不存在的记忆 {memory_id}: {e}")
            return success_response({"memory_id": memory_id}, "记忆已不存在")

        logger.error(f"删除记忆失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/schedule")
async def get_schedule():
    """获取已保存的日程文件"""
    try:
        schedule_file_path = "/Users/alexwood/Desktop/python/网页App/TodoList/backend/schedule.md"

        try:
            with open(schedule_file_path, 'r', encoding='utf-8') as f:
                schedule_content = f.read()

            # 获取文件修改时间
            file_stats = os.stat(schedule_file_path)
            last_modified = datetime.fromtimestamp(file_stats.st_mtime).strftime("%Y年%m月%d日 %H:%M:%S")

            return success_response({
                "schedule_content": schedule_content,
                "file_exists": True,
                "last_modified": last_modified,
                "file_name": "schedule.md"
            }, "日程文件读取成功")

        except FileNotFoundError:
            return success_response({
                "schedule_content": "暂无日程安排，请先使用AI生成日程功能。",
                "file_exists": False,
                "last_modified": None,
                "file_name": "schedule.md"
            }, "暂无日程文件")

    except Exception as e:
        logger.error(f"读取日程文件失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========== 日记 API 路由 ==========

@app.post("/api/diaries")
async def add_diary(request: AddDiaryRequest):
    """添加日记"""
    try:
        result = diary_manager.add_diary(
            content=request.content,
            mood=request.mood,
            tags=request.tags
        )

        if result["success"]:
            return success_response(result["diary"], "日记添加成功")
        else:
            raise HTTPException(status_code=500, detail=result.get("message", "添加日记失败"))

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"添加日记失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/diaries")
async def get_diaries(
    limit: int = 50,
    date_filter: str = Query(None, description="日期过滤器 (YYYY-MM-DD)")
):
    """获取日记列表"""
    try:
        diaries = diary_manager.get_diaries(limit=limit, date_filter=date_filter)
        return success_response({
            "diaries": diaries,
            "count": len(diaries)
        }, "获取日记成功")

    except Exception as e:
        logger.error(f"获取日记列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/diaries/{diary_id}")
async def delete_diary(diary_id: str):
    """删除日记"""
    try:
        result = diary_manager.delete_diary(diary_id)

        if result["success"]:
            return success_response({"diary_id": diary_id}, "日记删除成功")
        else:
            raise HTTPException(status_code=404, detail=result.get("message", "日记不存在"))

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除日记失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/diaries/statistics")
async def get_diary_statistics():
    """获取日记统计"""
    try:
        stats = diary_manager.get_diary_statistics()
        return success_response(stats, "获取日记统计成功")

    except Exception as e:
        logger.error(f"获取日记统计失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/diaries/{diary_id}")
async def get_diary_by_id(diary_id: str):
    """根据ID获取日记"""
    try:
        result = diary_manager.get_diary_by_id(diary_id)

        if result["success"]:
            return success_response(result["diary"], "获取日记成功")
        else:
            raise HTTPException(status_code=404, detail=result.get("message", "日记不存在"))

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取日记失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========== AI Chatbot API 路由 ==========


@app.get("/api/ai/chat/status")
async def chat_status():
    """检查AI聊天服务状态"""
    return success_response({
        "chatbot_available": mem0_service.openai_client is not None,
        "openai_available": OPENAI_AVAILABLE,
        "mem0_available": MEM0_AVAILABLE
    }, "AI聊天服务状态检查完成")


@app.get("/api/ai/chat/history")
async def get_chat_history(
    user_id: str = Query(default="alexwood", description="用户ID"),
    limit: int = Query(default=50, ge=1, le=200, description="消息数量限制")
):
    """获取用户对话历史"""
    history = chat_history_manager.get_chat_history(user_id, limit)
    sorted_history = sorted(history, key=lambda x: x.get('timestamp', ''))

    return success_response({
        "history": sorted_history,
        "count": len(sorted_history),
        "user_id": user_id
    }, "对话历史获取成功")

@app.get("/api/ai/chat/statistics")
async def get_chat_statistics(
    user_id: str = Query(default="alexwood", description="用户ID")
):
    """获取用户对话统计"""
    stats = chat_history_manager.get_chat_statistics(user_id)
    return success_response({
        "statistics": stats,
        "user_id": user_id
    }, "对话统计获取成功")

@app.delete("/api/ai/chat/history")
async def clear_chat_history(
    user_id: str = Query(default="alexwood", description="用户ID")
):
    """清空用户对话历史"""
    success = chat_history_manager.clear_chat_history(user_id)
    if success:
        return success_response(None, "对话历史已清空")
    else:
        raise HTTPException(status_code=404, detail="未找到对话历史")

@app.delete("/api/ai/chat/history/{message_id}")
async def delete_chat_message(
    message_id: str,
    user_id: str = Query(default="alexwood", description="用户ID")
):
    """删除特定对话消息"""
    success = chat_history_manager.delete_chat_message(user_id, message_id)
    if success:
        return success_response(None, "消息已删除")
    else:
        raise HTTPException(status_code=404, detail="未找到指定消息")

# ========== 异步AI任务API路由 ==========

@app.post("/api/ai/async/generate-schedule")
async def submit_async_schedule(request: AsyncScheduleRequest):
    """提交异步AI日程生成任务"""
    task_id = await task_manager.submit_async_task(
        "ai_schedule",
        {"query": request.query},
        request.user_id
    )
    return success_response({
        "task_id": task_id,
        "message": "AI日程生成任务已提交，请使用task_id查询进度"
    }, "任务提交成功")

@app.post("/api/ai/async/submit")
async def submit_async_task(request: AsyncTaskRequest):
    """提交异步AI任务"""
    task_id = await task_manager.submit_async_task(
        request.task_type,
        request.data,
        request.user_id
    )
    return success_response({
        "task_id": task_id,
        "task_type": request.task_type,
        "message": f"异步任务已提交，请使用task_id查询进度"
    }, "任务提交成功")

@app.get("/api/ai/async/status/{task_id}")
async def get_async_task_status(task_id: str):
    """获取异步任务状态"""
    status = await task_manager.get_task_status(task_id)
    if status:
        return success_response(status, "任务状态获取成功")
    else:
        raise HTTPException(status_code=404, detail="任务未找到")

@app.delete("/api/ai/async/cancel/{task_id}")
async def cancel_async_task(task_id: str):
    """取消异步任务"""
    success = await task_manager.cancel_task(task_id)
    if success:
        return success_response({"task_id": task_id}, "任务已取消")
    else:
        raise HTTPException(status_code=404, detail="任务未找到或无法取消")

@app.get("/api/ai/async/tasks")
async def list_async_tasks(
    user_id: str = Query(default="alexwood", description="用户ID"),
    status: Optional[str] = Query(None, description="按状态过滤")
):
    """列出用户的异步任务"""
    tasks = []
    for task_info in task_manager.async_tasks.values():
        if task_info.user_id == user_id:
            if status is None or task_info.status.value == status:
                tasks.append(task_info.to_dict())

    tasks.sort(key=lambda x: x["created_at"], reverse=True)

    return success_response({
        "tasks": tasks,
        "count": len(tasks),
        "user_id": user_id
    }, "任务列表获取成功")

# ========== 启动服务器 ==========

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    logger.info("🚀 启动TaskMaster AI后端服务器（简化版）...")
    logger.info(f"📱 API服务器: http://localhost:8001")
    logger.info(f"✅ 统一Mem0服务: {'可用' if MEM0_AVAILABLE else '不可用'}")
    logger.info(f"✅ OpenAI服务: {'可用' if OPENAI_AVAILABLE else '不可用'}")

    uvicorn.run(app, host="0.0.0.0", port=8001)