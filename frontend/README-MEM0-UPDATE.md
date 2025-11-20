# Frontend 更新 - Mem0 后端集成

本文档描述了前端如何适配新的基于 mem0 的后端系统。

## 🔄 主要变更

### 1. API 接口更新

#### ✅ 保留的端点
- `GET /` - 根路径检查
- `GET /api/health` - 健康检查
- `GET /api/tasks` - 获取任务列表
- `POST /api/tasks` - 创建任务
- `POST /api/tasks/{id}/toggle` - 切换任务状态
- `DELETE /api/tasks/{id}` - 删除任务
- `POST /api/ai/generate-schedule` - AI日程生成

#### ❌ 移除的端点
- `PUT /api/tasks/{id}` - 更新任务（使用删除+重新创建替代）
- `POST /api/ai/daily-plan` - 日计划生成
- `POST /api/ai/weekly-plan` - 周计划生成
- `POST /api/ai/emotional-insights` - 情感洞察
- `POST /api/memories` - 添加记忆
- `POST /api/memories/search` - 搜索记忆
- `GET /api/memories/{id}` - 获取记忆
- `DELETE /api/memories/{id}` - 删除记忆
- `POST /api/memories/recommendations` - 记忆推荐

### 2. 数据模型更新

#### Task 接口变化
```typescript
// 旧版本
interface Task {
  id: string;
  name: string;
  description?: string;
  priority: 'high' | 'medium' | 'low';
  due_date?: string;
  list_name: string;        // ❌ 移除
  completed: boolean;
  status: string;
  created_at: string;
  updated_at: string;
  completed_at?: string;
  memory_id?: string;       // ❌ 移除
}

// 新版本
interface Task {
  id: string;
  name: string;
  description?: string;
  priority: 'high' | 'medium' | 'low';
  due_date?: string;
  completed: boolean;
  status: string;
  created_at: string;
  updated_at: string;
  completed_at?: string;
  user_id: string;          // ✅ 新增
}
```

#### 请求接口简化
```typescript
// 移除了 list_name 字段
interface AddTaskRequest {
  name: string;
  description?: string;
  priority?: 'high' | 'medium' | 'low';
  due_date?: string;
  // list_name?: string;  // ❌ 移除
}
```

### 3. 新的 API 客户端

创建了新的 API 客户端文件：
- `lib/api-new.ts` - 专门适配新后端的简化客户端
- `lib/api.ts` - 更新以移除不支持的端点
- `test-backend-connection.js` - 连接测试脚本

#### 新功能
```typescript
// 安全的 API 调用包装器
export const safeApiCall = async <T>(
  apiCall: () => Promise<T>,
  fallback?: T
): Promise<{ data?: T; error?: string; success: boolean }>

// API 可用性检查
export const checkApiAvailability = async (): Promise<{
  api: boolean;
  mem0: boolean;
  overall: boolean;
}>
```

## 🛠️ 使用指南

### 1. 基本任务操作

```typescript
import { api } from '@/lib/api';

// 获取任务
const tasks = await api.getTasks('user123');

// 创建任务
const newTask = await api.createTask({
  name: '新任务',
  description: '任务描述',
  priority: 'high'
}, 'user123');

// 切换任务状态
const updatedTask = await api.toggleTask(taskId, 'user123');

// 删除任务
await api.deleteTask(taskId, 'user123');
```

### 2. AI 日程生成

```typescript
// 生成 AI 日程
const schedule = await api.generateSchedule('user123', '工作习惯');
console.log(schedule.data.markdown_schedule);
```

### 3. 错误处理

```typescript
import { safeApiCall } from '@/lib/api-new';

// 安全的 API 调用
const result = await safeApiCall(
  () => api.getTasks('user123'),
  { tasks: [], count: 0 }
);

if (result.success) {
  console.log('任务列表:', result.data);
} else {
  console.error('获取任务失败:', result.error);
}
```

### 4. 健康检查

```typescript
import { checkApiAvailability } from '@/lib/api-new';

const availability = await checkApiAvailability();
console.log({
  'API 可用': availability.api,
  'Mem0 可用': availability.mem0,
  '整体状态': availability.overall
});
```

## 🔄 迁移步骤

### 1. 更新导入
```typescript
// 旧方式
import { api } from '@/lib/api';

// 新方式（推荐）
import { api, newApi, safeApiCall } from '@/lib/api-new';
```

### 2. 移除不支持的调用
```typescript
// ❌ 这些调用不再支持
await api.updateTask(taskId, updateData);
await api.getDailyPlan();
await api.addMemory(memoryData);
await api.searchMemories(searchData);

// ✅ 使用替代方案
await api.deleteTask(taskId);
await api.createTask(newTaskData);
// 记忆操作现在通过任务管理自动处理
```

### 3. 处理任务更新
```typescript
// 旧的更新方式
await api.updateTask(taskId, { name: '新名称' });

// 新的方式：删除后重新创建
await api.deleteTask(taskId);
await api.createTask({ name: '新名称', ...其他属性 });
```

## 🧪 测试

### 运行连接测试
```bash
cd frontend
node test-backend-connection.js
```

### 预期输出
```
🔍 测试后端连接...
✅ 根路径正常
✅ 健康检查正常
✅ 任务获取正常
✅ 任务创建正常
✅ 任务状态切换正常
✅ 任务删除正常
✅ AI日程生成正常
🎉 后端连接测试完成！
```

## 📋 组件更新建议

### 1. Task 组件
- 移除 `list_name` 相关字段
- 添加 `user_id` 支持
- 更新错误处理以适应新的响应格式

### 2. Schedule 组件
- 使用 `markdown_schedule` 字段显示 AI 生成的日程
- 处理空任务列表的情况
- 添加 Mem0 状态指示

### 3. Memory 组件
- 简化记忆管理界面
- 重点展示 AI 日程生成功能
- 移除直接记忆操作功能

### 4. Error Handling
- 使用 `safeApiCall` 包装所有 API 调用
- 添加网络错误和 API 错误的友好提示
- 实现自动重试机制

## 🔧 开发环境设置

### 1. 启动后端
```bash
cd backend
python main.py
```

### 2. 启动前端
```bash
cd frontend
npm run dev
```

### 3. 验证连接
```bash
node test-backend-connection.js
```

## 📊 性能优化

### 1. 缓存策略
- 任务列表缓存 5 分钟
- 健康检查缓存 1 分钟
- AI 日程生成不缓存

### 2. 错误恢复
- 网络错误自动重试 3 次
- 优雅降级到本地存储
- 用户友好的错误提示

### 3. 用户体验
- 加载状态指示
- 实时状态同步
- 离线功能支持

## 🐛 故障排除

### 常见问题

1. **连接被拒绝**
   - 确保后端服务器正在运行
   - 检查端口 8001 是否可用
   - 验证防火墙设置

2. **Mem0 服务不可用**
   - 检查 API 密钥配置
   - 验证网络连接
   - 查看后端日志

3. **任务创建失败**
   - 检查请求格式
   - 验证必需字段
   - 查看后端错误响应

### 调试工具
```typescript
// 启用详细日志
console.log('API Request:', request);
console.log('API Response:', response);

// 使用 safeApiCall 进行调试
const result = await safeApiCall(apiCall);
if (!result.success) {
  console.error('API Error:', result.error);
}
```

## 📈 后续计划

1. **功能增强**
   - 添加任务分类
   - 实现任务搜索
   - 支持批量操作

2. **性能优化**
   - 实现更智能的缓存
   - 添加离线支持
   - 优化加载性能

3. **用户体验**
   - 添加更多动画效果
   - 改进响应式设计
   - 增强无障碍功能

---

**更新日期**: 2025-11-10
**版本**: 1.0.0
**状态**: ✅ 完成并测试通过