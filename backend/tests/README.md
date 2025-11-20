# TaskMaster AI Backend 测试套件

本文件夹包含了TaskMaster AI后端系统的完整测试套件，专门针对mem0数据库集成和API功能。

## 📋 测试文件概览

### 核心测试文件

1. **`test_mem0_client.py`** - Mem0客户端功能测试
   - 测试mem0 MemoryClient的所有核心功能
   - 验证记忆的添加、搜索、更新、删除
   - 测试任务记忆管理功能
   - 验证日期范围搜索和用户隔离

2. **`test_task_mem0_integration.py`** - 任务与Mem0集成测试
   - 测试任务创建与mem0同步
   - 验证任务状态切换的同步
   - 测试任务删除的同步
   - 验证并发操作和用户隔离
   - 测试错误处理和恢复

3. **`test_api_endpoints.py`** - API端点测试
   - 测试所有FastAPI端点
   - 验证任务CRUD操作
   - 测试AI日程生成功能
   - 验证用户隔离和权限
   - 测试错误处理和验证

4. **`test_config.py`** - 配置模块测试
   - 测试所有配置项
   - 验证API密钥轮动
   - 测试mem0配置
   - 验证配置验证逻辑

### 现有测试文件

5. **`test_task_manager.py`** - 任务管理器测试
6. **`test_get_memory_history.py`** - 记忆历史测试

## 🚀 快速开始

### 运行所有测试
```bash
python tests/run_tests.py
```

### 运行特定类型的测试
```bash
# 只运行mem0相关测试
python tests/run_tests.py --type mem0 --verbose

# 只运行集成测试
python tests/run_tests.py --type integration

# 只运行API测试
python tests/run_tests.py --type api --coverage

# 只运行配置测试
python tests/run_tests.py --type config

# 运行单元测试（排除集成和API测试）
python tests/run_tests.py --type unit
```

### 生成覆盖率报告
```bash
python tests/run_tests.py --type all --coverage
```

### 检查测试依赖
```bash
python tests/run_tests.py --check-deps
```

### 显示测试信息
```bash
python tests/run_tests.py --info
```

## 📊 测试类型说明

### 1. Mem0测试 (`--type mem0`)
- **目标**: 验证mem0 MemoryClient的所有功能
- **范围**: 记忆操作、任务记忆、搜索功能、用户隔离
- **依赖**: mem0服务连接

### 2. 集成测试 (`--type integration`)
- **目标**: 验证任务管理与mem0的集成
- **范围**: 任务同步、状态管理、并发操作
- **依赖**: mem0服务连接

### 3. API测试 (`--type api`)
- **目标**: 验证所有API端点
- **范围**: CRUD操作、验证、错误处理、CORS
- **依赖**: FastAPI应用

### 4. 配置测试 (`--type config`)
- **目标**: 验证配置系统
- **范围**: API密钥、mem0配置、验证逻辑
- **依赖**: 无外部依赖

### 5. 单元测试 (`--type unit`)
- **目标**: 验证独立组件功能
- **范围**: 排除集成和API测试的单元测试
- **依赖**: 最小化外部依赖

## 🛠️ 测试配置

### pytest配置 (`pytest.ini`)
- 测试发现规则
- 输出格式配置
- 标记定义
- 异步测试支持

### 测试依赖 (`requirements-test.txt`)
```
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0
httpx==0.25.2
```

## 🧪 测试环境

### 环境变量
测试套件不需要环境变量，所有配置都硬编码在`config.py`中。

### 必需服务
- **Mem0云服务**: 用于记忆存储和检索
- **Gemini API**: 用于AI功能

### 测试数据隔离
- 每个测试使用唯一的用户ID
- 测试数据不会影响生产数据
- 测试完成后自动清理

## 📝 编写新测试

### 添加新的测试文件
1. 文件名以`test_`开头
2. 测试类以`Test`开头
3. 测试方法以`test_`开头

### 测试模式示例
```python
import pytest
from mem0_client import Mem0ClientService

class TestNewFeature:
    def test_basic_functionality(self):
        """测试基本功能"""
        service = Mem0ClientService("test_user")
        assert service.initialize() is True

    def test_error_handling(self):
        """测试错误处理"""
        service = Mem0ClientService("test_user")
        with pytest.raises(Exception):
            # 测试异常情况
            pass
```

### 使用fixtures
```python
@pytest.fixture
def mem0_service():
    """创建测试用的mem0服务"""
    service = Mem0ClientService("test_user")
    service.initialize()
    return service

def test_with_fixture(self, mem0_service):
    """使用fixture的测试"""
    result = mem0_service.add_memory("测试内容")
    assert result is not None
```

## 🔍 故障排除

### 常见问题

1. **mem0连接失败**
   - 检查API密钥是否正确
   - 确认网络连接正常
   - 验证组织ID和项目ID

2. **测试依赖缺失**
   ```bash
   pip install -r requirements-test.txt
   ```

3. **异步测试失败**
   - 确保使用`pytest-asyncio`
   - 检查异步fixture的scope设置

4. **覆盖率报告生成失败**
   ```bash
   pip install pytest-cov
   ```

### 调试测试
```bash
# 运行单个测试文件
python -m pytest tests/test_mem0_client.py -v -s

# 运行特定测试方法
python -m pytest tests/test_mem0_client.py::TestMem0ClientService::test_add_memory_success -v

# 显示详细输出
python tests/run_tests.py --type mem0 --verbose
```

## 📈 测试覆盖率

### 覆盖率目标
- **整体覆盖率**: ≥ 80%
- **核心模块**: ≥ 90%
- **关键功能**: 100%

### 生成覆盖率报告
```bash
python tests/run_tests.py --type all --coverage
```

覆盖率报告将生成在`htmlcov/`目录中，可以通过浏览器查看：
```bash
open htmlcov/index.html
```

## 🤝 贡献指南

### 添加新测试
1. 为新功能编写对应的测试
2. 确保测试覆盖正常和异常情况
3. 使用描述性的测试名称
4. 添加适当的测试文档

### 测试标准
- 每个测试应该独立运行
- 测试应该快速执行
- 使用有意义的断言
- 添加适当的错误处理测试

### 提交前检查
```bash
# 运行所有测试
python tests/run_tests.py

# 检查覆盖率
python tests/run_tests.py --type all --coverage

# 确保没有测试失败
```

## 📞 支持

如果遇到测试相关问题：
1. 检查本README的故障排除部分
2. 查看测试日志和错误信息
3. 确认所有依赖已正确安装
4. 检查网络连接和服务状态

---

**最后更新**: 2025-11-10
**版本**: 1.0.0
**维护者**: TaskMaster AI Team