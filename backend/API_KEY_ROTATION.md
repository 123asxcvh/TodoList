# API Key 轮换功能说明

## 功能概述

实现了Gemini API Key的自动轮换功能，每次调用API时都会自动切换到下一个API Key，从而实现负载均衡和避免单一API Key的速率限制。

## 实现特点

- ✅ **自动轮换**: 每次API调用都会自动切换到下一个Key
- ✅ **循环使用**: 5个API Key按顺序循环使用
- ✅ **线程安全**: 支持多线程并发调用
- ✅ **状态监控**: 提供API端点查看轮换状态
- ✅ **零依赖**: 纯Python实现，无需额外依赖

## 配置说明

### API Key 配置

在 `config.py` 中配置了5个Gemini API Key：

```python
GEMINI_API_KEYS: List[str] = [
    "AIzaSyCE_ElNSSTIQBpJzF6jlCQwjYcTryW6spI",
    "AIzaSyAShBvPYhIkp8-BUGEWeCoYUyRY2HkMMhA",
    "AIzaSyDN30ActMa4_4qR26zHaJbuH0stcvxSR8E",
    "AIzaSyDjenCVJ-dG44KnLNFp9RxB6NNDAdLvJw0",
    "AIzaSyAy2X5QX67wCkp0bIEI3i0hAvssskczVBA"
]
```

## 使用方法

### 1. 在代码中使用

```python
from api_key_manager import get_api_key_manager
from mem0_service import get_mem0_service

# 获取服务实例
service = get_mem0_service()
manager = get_api_key_manager()

# 每次调用AI功能都会自动轮换API Key
result = service.chat_with_memories("你好，今天天气怎么样？")

# 查看当前状态
status = manager.get_status()
print(f"当前使用第{status['current_key_index']}个API Key")
print(f"已调用{status['call_count']}次")
```

### 2. 通过API端点

#### 查看API Key轮换状态
```bash
GET /api/ai/api-key/status
```

响应示例：
```json
{
  "success": true,
  "data": {
    "current_key_index": 2,
    "total_keys": 5,
    "call_count": 15,
    "last_rotation": "2025-11-17T21:11:06.048074",
    "current_index": 2,
    "next_index": 3,
    "current_key_preview": "AIzaSyDN30...",
    "next_key_preview": "AIzaSyDjen...",
    "total_api_keys": 5,
    "api_keys_configured": 5
  },
  "message": "API Key状态获取成功"
}
```

#### 重置调用计数器
```bash
POST /api/ai/api-key/reset-counter
```

## 技术实现

### 核心组件

1. **Config类** (`config.py`)
   - 存储所有API Key
   - 提供自动轮换的`get_api_key(auto_rotate=True)`方法

2. **APIKeyManager类** (`api_key_manager.py`)
   - 管理API Key轮换逻辑
   - 线程安全的计数器和状态管理
   - 提供OpenAI客户端获取方法

3. **Mem0Service类** (`mem0_service.py`)
   - 集成API Key轮换到AI对话功能
   - 每次调用`get_openai_client()`都会自动轮换

### 轮换逻辑

```python
# 每次获取API Key时自动轮换
def get_api_key(cls, auto_rotate: bool = True) -> str:
    current_key = cls.GEMINI_API_KEYS[cls._current_key_index]

    if auto_rotate:
        cls._current_key_index = (cls._current_key_index + 1) % len(cls.GEMINI_API_KEYS)

    return current_key
```

## 测试

运行测试脚本验证功能：

```bash
# 基础功能测试
python test_api_key_rotation.py

# 实际调用测试
python test_real_api_calls.py
```

## 日志记录

系统会记录每次API调用的Key轮换情况：

```
2025-11-17 21:11:06,007 - INFO - API调用 #1 - 使用Key 1: AIzaSyCE_ElNSST...
2025-11-17 21:11:06,017 - INFO - API调用 #2 - 使用Key 2: AIzaSyAShBvPYhI...
```

## 注意事项

1. **API Key安全性**: 所有API Key都在服务端配置，不会暴露给前端
2. **错误处理**: 如果某个API Key失效，系统仍会继续轮换到下一个Key
3. **监控建议**: 建议定期检查API使用情况和轮换状态
4. **配置管理**: 如需修改API Key，只需更新`config.py`中的配置

## 扩展功能

可以根据需要扩展以下功能：
- 添加API Key健康检查
- 实现智能负载均衡（根据响应时间选择最佳Key）
- 添加API使用统计和分析
- 支持动态添加/删除API Key