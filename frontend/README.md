# TaskMaster AI Frontend

基于 Next.js 15 + TypeScript + Tailwind CSS 构建的智能任务管理系统前端。

## 技术栈

- **Next.js 15** - React 框架，使用 App Router
- **TypeScript** - 类型安全
- **Tailwind CSS** - 实用优先的 CSS 框架
- **shadcn/ui** - 高质量 UI 组件库
- **TanStack Query** - 数据获取和状态管理
- **Sonner** - Toast 通知

## 快速开始

### 安装依赖

```bash
npm install
# 或
yarn install
# 或
pnpm install
```

### 开发模式

```bash
npm run dev
# 或
yarn dev
# 或
pnpm dev
```

打开 [http://localhost:3000](http://localhost:3000) 查看应用。

### 构建生产版本

```bash
npm run build
npm run start
```

## 项目结构

```
frontend/
├── app/                    # Next.js App Router
│   ├── layout.tsx         # 根布局
│   ├── page.tsx           # 首页
│   ├── providers.tsx      # 全局提供者
│   └── globals.css        # 全局样式
├── components/            # React 组件
│   ├── ui/               # shadcn/ui 组件
│   ├── TaskInput.tsx     # 任务输入组件
│   ├── ScheduleTimeline.tsx  # 日程时间线
│   ├── DailyStats.tsx    # 每日统计
│   └── MemoryManager.tsx  # 记忆管理
├── lib/                  # 工具函数和 API 客户端
│   ├── api.ts           # API 客户端
│   └── utils.ts         # 工具函数
└── public/              # 静态资源
```

## 功能特性

- ✅ 任务管理（添加、删除、优先级）
- ✅ AI 驱动的日程生成
- ✅ 记忆管理系统
- ✅ 实时统计和洞察
- ✅ 响应式设计
- ✅ 暗色模式支持（通过 next-themes）

## API 配置

默认 API 地址为 `http://localhost:8000`，可在 `lib/api.ts` 中修改。

## 开发说明

- 所有客户端组件需要使用 `"use client"` 指令
- UI 组件位于 `components/ui/`，基于 shadcn/ui
- API 调用统一通过 `lib/api.ts` 管理
- 样式使用 Tailwind CSS，设计系统定义在 `app/globals.css`

## 许可证

MIT
