"use client";

import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { TodoTasks, Priority } from "@/components/TodoTasks";
import { CompletedTasks } from "@/components/CompletedTasks";
import { DailyStats } from "@/components/DailyStats";
import MemoryManager from "@/components/MemoryManager";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Calendar, Brain, MessageCircleCode, CheckSquare, ListTodo, Loader2, X } from "lucide-react";
import { toast } from "sonner";
import { api, AddTaskRequest } from "@/lib/api";
import { useAsyncAITask, formatTaskStatus, getTaskDuration } from "./useAsyncAITask";
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkBreaks from 'remark-breaks';
import rehypeHighlight from 'rehype-highlight';
import rehypeRaw from 'rehype-raw';

// 统一的Task接口，包含所有必要的字段
interface Task {
  id: string;
  title: string;
  priority: Priority;
  estimatedTime: number;
  description?: string;
  completed?: boolean;
  due_date?: string;
  optimization?: string;
  created_at?: string;
  completed_at?: string;
}

export default function Home() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [aiInsights, setAiInsights] = useState<string>("");
  const [userId] = useState("alexwood");
  const [apiConnected, setApiConnected] = useState(false);
  const [loading, setLoading] = useState(true);

  // 使用异步AI任务Hook
  const {
    currentTask,
    isLoading: isTaskLoading,
    error: taskError,
    generateScheduleAsync,
    cancelCurrentTask
  } = useAsyncAITask({
    onSuccess: async (result) => {
      // 任务完成，重新加载日程文件
      await loadAIInsights();
      toast.success(`🤖 AI已基于 ${result.memories_used || 0} 条记忆为 ${result.tasks_count || 0} 个待办事项生成智能日程！`);
    },
    onError: (error) => {
      console.error('异步任务失败:', error);
    },
    onProgress: (progress) => {
      console.log(`任务进度: ${progress.toFixed(1)}%`);
    }
  });

  // Check API connection and load tasks on component mount
  useEffect(() => {
    const initializeApp = async () => {
      try {
        const health = await api.healthCheck();
        setApiConnected(true);
        console.log("✅ API连接成功:", health);

        // Load tasks from backend
        await loadTasks();

        // Load AI insights
        await loadAIInsights();
      } catch (error) {
        console.log("⚠️ API连接失败，尝试加载任务:", error);
        setApiConnected(false);
        // 即使后端未连接，也尝试加载任务（可能后端稍后启动）
        try {
          await loadTasks();
        } catch (loadError) {
          console.log("加载任务失败:", loadError);
        }
      } finally {
        setLoading(false);
      }
    };

    initializeApp();
  }, []);

  const loadTasks = async () => {
    try {
      console.log("📥 正在从后端加载任务，用户ID:", userId);
      const result = await api.getTasks(userId);
      console.log("📥 后端返回结果:", result);
      
      if (result.success && result.data.tasks) {
        // Convert backend tasks to frontend format
        const frontendTasks: Task[] = result.data.tasks.map(task => ({
          id: task.id,
          title: task.name,
          description: task.description,
          priority: task.priority as Priority,
          estimatedTime: 30, // Default estimated time
          completed: task.completed,
          due_date: task.due_date,
          optimization: task.optimization || "basic",
          created_at: task.created_at,
          completed_at: task.completed_at || undefined
        }));
        setTasks(frontendTasks);
        console.log(`✅ 成功加载 ${frontendTasks.length} 个任务`);
      } else {
        console.warn("⚠️ 后端返回空任务列表或格式不正确");
        setTasks([]);
      }
    } catch (error) {
      console.error("❌ 加载任务失败:", error);
      // 如果后端未运行，设置空数组（避免显示旧数据）
      if (!apiConnected) {
        setTasks([]);
      }
    }
  };

  const loadAIInsights = async () => {
    // 从本地文件加载已保存的日程安排
    try {
      console.log("📅 正在从本地文件加载日程...");
      const response = await api.getSchedule();

      if (response.success && response.data.file_exists) {
        setAiInsights(response.data.schedule_content);
        console.log("✅ 成功加载本地日程文件");
      } else {
        console.log("📄 本地日程文件不存在，初始化为空");
        setAiInsights("");
      }
    } catch (error) {
      console.error("❌ 加载本地日程失败:", error);
      setAiInsights("");
    }
  };

  const handleAddTask = async (taskData: Omit<Task, "id">) => {
    // 始终尝试调用后端，即使 apiConnected 为 false（可能刚启动）
    try {
      // Convert to backend format
      const addRequest: AddTaskRequest = {
        name: taskData.title,
        description: taskData.description,
        priority: taskData.priority,
        due_date: taskData.due_date
      };

      // 调用后端 API - 后端会自动将任务添加到 memory（拼接任务名称和描述）
      console.log("📤 调用后端 API 添加任务:", addRequest);
      const result = await api.createTask(addRequest, userId);
      
      if (result.success) {
        // 更新 API 连接状态
        if (!apiConnected) {
          setApiConnected(true);
        }

        // Convert back to frontend format - 注意数据在 data 字段中
        const newTask: Task = {
          id: result.data.task.id,
          title: result.data.task.name,
          description: result.data.task.description,
          priority: result.data.task.priority as Priority,
          estimatedTime: taskData.estimatedTime,
          completed: result.data.task.completed,
          due_date: result.data.task.due_date
        };
        setTasks([...tasks, newTask]);
        toast.success("任务已添加");
        console.log("✅ 任务添加成功，已写入 mem0");

        // 重新加载任务列表以确保同步
        await loadTasks();
      } else {
        throw new Error("后端返回失败");
      }
    } catch (error) {
      console.error("❌ 添加任务失败:", error);
      toast.error("添加任务失败，使用本地模式");
      // Fallback to local mode
      fallbackAddTask(taskData);
    }
  };

  const fallbackAddTask = (taskData: Omit<Task, "id">) => {
    const newTask: Task = {
      ...taskData,
      id: `task-${Date.now()}-${Math.random().toString(36).slice(2, 11)}`,
    };
    setTasks([...tasks, newTask]);
    toast.success("任务已添加（本地模式）");
  };

  const handleCompleteTask = async (id: string) => {
    const task = tasks.find(t => t.id === id);
    if (!task) return;

    // 始终尝试调用后端
    try {
      // 后端会自动处理记忆：完成任务时删除记忆，恢复时重新添加
      await api.toggleTask(id, userId);
      const wasCompleted = task.completed;

      // 添加完成时间
      const updatedTasks = tasks.map(t =>
        t.id === id ? {
          ...t,
          completed: !t.completed,
          completed_at: !wasCompleted ? new Date().toISOString() : undefined
        } : t
      );

      setTasks(updatedTasks);

      if (!apiConnected) {
        setApiConnected(true);
      }

      toast.success(wasCompleted ? "任务已恢复" : "任务已完成");
    } catch (error) {
      console.error("完成任务失败:", error);
      // 如果后端失败，使用本地模式
      const updatedTasks = tasks.map(t =>
        t.id === id ? {
          ...t,
          completed: !t.completed,
          completed_at: !t.completed ? new Date().toISOString() : undefined
        } : t
      );

      setTasks(updatedTasks);
      toast.error("操作失败，使用本地模式");
    }
  };

  const handleRemoveTask = async (id: string) => {
    const task = tasks.find(t => t.id === id);
    if (!task) return;

    // 始终尝试调用后端
    try {
      // 后端会自动从 memory 删除任务相关的记忆
      await api.deleteTask(id, userId);
      setTasks(tasks.filter(task => task.id !== id));
      
      if (!apiConnected) {
        setApiConnected(true);
      }
      
      toast.success("任务已删除");
    } catch (error) {
      console.error("删除任务失败:", error);
      // 如果后端失败，使用本地模式
      setTasks(tasks.filter(task => task.id !== id));
      toast.error("删除任务失败，使用本地模式");
    }
  };

  const handleGenerateSchedule = async () => {
    if (pendingTasks.length === 0) {
      toast.error("请先添加一些待办事项");
      return;
    }

    if (!apiConnected) {
      toast.error("AI服务不可用，请检查连接");
      return;
    }

    // 使用异步AI调用
    console.log("🤖 正在提交异步AI日程生成任务...");
    console.log("📝 当前待办事项数量:", pendingTasks.length);

    await generateScheduleAsync(userId, "请为我制定今天的详细时间安排，考虑我的工作习惯和偏好");
  };

  
  const pendingTasks = tasks.filter(task => !task.completed);
  const completedTasks = tasks.filter(task => task.completed);
  const totalTime = pendingTasks.reduce((sum, task) => sum + task.estimatedTime, 0);
  const highPriorityCount = pendingTasks.filter(task => task.priority === "high").length;

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-subtle flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">正在连接服务器...</p>
        </div>
      </div>
    );
  }

  // 异步任务进度组件 - 隐藏进度显示
  const AsyncTaskProgress = () => {
    // 不显示任何进度信息，让AI在后台默默处理
    return null;
  };

  return (
    <div className="min-h-screen bg-gradient-subtle">
      {/* 异步任务进度 */}
      <AsyncTaskProgress />

      {/* Header */}
      <header className="bg-card/50 backdrop-blur-sm border-b border-border sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gradient-primary rounded-lg">
                <Calendar className="w-6 h-6 text-primary-foreground" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-foreground">TaskMaster AI</h1>
                <p className="text-xs text-muted-foreground flex items-center gap-2">
                  智能任务管理助手
                  {apiConnected ? (
                    <span className="flex items-center gap-1 text-green-600">
                      <Brain className="w-3 h-3" />
                      AI已连接
                    </span>
                  ) : (
                    <span className="flex items-center gap-1 text-orange-600">
                      <Brain className="w-3 h-3" />
                      本地模式
                    </span>
                  )}
                </p>
              </div>
            </div>

            <Button
              onClick={handleGenerateSchedule}
              disabled={tasks.length === 0 || isTaskLoading}
              className="bg-gradient-accent hover:opacity-90 transition-smooth shadow-soft"
            >
              {isTaskLoading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  AI正在生成日程...
                </>
              ) : (
                <>
                  <Brain className="w-4 h-4 mr-2" />
                  AI生成日程
                </>
              )}
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-6">
          {/* Stats */}
          <DailyStats
            totalTasks={pendingTasks.length}
            totalTime={totalTime}
            highPriorityCount={highPriorityCount}
          />


          {/* Task Management */}
          <div>
            <Tabs defaultValue="pending" className="w-full">
              <TabsList className="grid w-full grid-cols-3">
                <TabsTrigger value="pending" className="flex items-center gap-2">
                  <ListTodo className="w-4 h-4" />
                  待办事项
                  {pendingTasks.length > 0 && (
                    <span className="ml-1 px-2 py-0.5 bg-blue-100 text-blue-800 text-xs rounded-full">
                      {pendingTasks.length}
                    </span>
                  )}
                </TabsTrigger>
                <TabsTrigger value="completed" className="flex items-center gap-2">
                  <CheckSquare className="w-4 h-4" />
                  已完成
                  {completedTasks.length > 0 && (
                    <span className="ml-1 px-2 py-0.5 bg-green-100 text-green-800 text-xs rounded-full">
                      {completedTasks.length}
                    </span>
                  )}
                </TabsTrigger>
                <TabsTrigger value="memories" className="flex items-center gap-2">
                  <MessageCircleCode className="w-4 h-4" />
                  记忆管理
                </TabsTrigger>
              </TabsList>

              <TabsContent value="pending" className="mt-4">
                <TodoTasks
                  tasks={pendingTasks}
                  onAddTask={handleAddTask}
                  onCompleteTask={handleCompleteTask}
                  onRemoveTask={handleRemoveTask}
                />
              </TabsContent>

              <TabsContent value="completed" className="mt-4">
                <CompletedTasks
                  tasks={completedTasks}
                  onRestoreTask={handleCompleteTask}
                  onDeleteTask={handleRemoveTask}
                />
              </TabsContent>

              <TabsContent value="memories" className="mt-4">
                <div className="bg-white/50 backdrop-blur-sm border border-gray-200 rounded-lg overflow-hidden">
                  <MemoryManager userId={userId} />
                </div>
              </TabsContent>

              </Tabs>
          </div>

          {/* AI Insights Section - Moved to Bottom */}
          {apiConnected && (
            <div className="bg-card/50 backdrop-blur-sm border border-border rounded-lg p-6">
              <div className="flex items-center gap-2 mb-4">
                <Brain className="w-5 h-5 text-primary" />
                <h3 className="text-lg font-semibold">AI 洞察</h3>
              </div>
              {aiInsights ? (
                <div className="prose prose-sm dark:prose-invert max-w-none prose-headings:text-foreground
                  prose-p:text-muted-foreground prose-p:leading-10 prose-p:mb-6
                  prose-strong:text-foreground prose-em:text-muted-foreground
                  prose-li:text-muted-foreground prose-li:leading-9 prose-li:mb-4 prose-li:marker:text-muted-foreground
                  prose-ul:text-muted-foreground prose-ul:leading-9 prose-ul:mb-8 prose-ul:marker:text-muted-foreground
                  prose-ol:text-muted-foreground prose-ol:leading-9 prose-ol:mb-8 prose-ol:marker:text-muted-foreground
                  prose-code:text-foreground prose-code:bg-muted prose-code:px-1 prose-code:py-0.5 prose-code:rounded
                  prose-blockquote:text-muted-foreground prose-blockquote:leading-9 prose-blockquote:border-l-4 prose-blockquote:border-l-border prose-blockquote:pl-4 prose-blockquote:my-8
                  prose-h1:mb-10 prose-h1:mt-12 prose-h1:text-5xl prose-h1:font-bold prose-h1:leading-tight
                  prose-h2:mb-8 prose-h2:mt-10 prose-h2:text-4xl prose-h2:font-bold prose-h2:leading-tight
                  prose-h3:mb-7 prose-h3:mt-8 prose-h3:text-3xl prose-h3:font-bold prose-h3:leading-tight
                  prose-h4:mb-6 prose-h4:mt-7 prose-h4:text-2xl prose-h4:font-semibold prose-h4:leading-tight
                  prose-hr:border-border prose-hr:my-12 prose-hr:border-t
                  prose-table:border-border prose-table:my-8
                  prose-th:text-foreground prose-th:border-border prose-th:bg-muted/50
                  prose-td:text-muted-foreground prose-td:border-border
                  [&>*]:my-6
                  list-disc:inside list-outside:list-decimal
                ">
                  <ReactMarkdown
                    remarkPlugins={[remarkGfm, remarkBreaks]}
                    rehypePlugins={[rehypeHighlight, rehypeRaw]}
                    components={{
                      code({node, inline, className, children, ...props}: any) {
                        const match = /language-(\w+)/.exec(className || '');
                        return !inline && match ? (
                          <div className="relative">
                            <pre className={`bg-muted p-4 rounded-lg overflow-x-auto ${className}`}>
                              <code className={`text-sm ${className}`}>{children}</code>
                            </pre>
                          </div>
                        ) : (
                          <code className={`bg-muted px-1 py-0.5 rounded text-sm ${className}`} {...props}>
                            {children}
                          </code>
                        );
                      },
                      a({href, children, ...props}: any) {
                        return (
                          <a
                            href={href}
                            className="text-primary hover:text-primary/80 underline transition-colors"
                            target="_blank"
                            rel="noopener noreferrer"
                            {...props}
                          >
                            {children}
                          </a>
                        );
                      },
                      blockquote({children}: any) {
                        return (
                          <blockquote className="border-l-4 border-l-primary pl-4 italic">
                            {children}
                          </blockquote>
                        );
                      },
                      table({children}: any) {
                        return (
                          <div className="overflow-x-auto">
                            <table className="min-w-full divide-y divide-border">
                              {children}
                            </table>
                          </div>
                        );
                      },
                      th({children}: any) {
                        return (
                          <th className="px-6 py-3 text-left text-xs font-medium text-muted-foreground uppercase tracking-wider bg-muted/50">
                            {children}
                          </th>
                        );
                      },
                      td({children}: any) {
                        return (
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-muted-foreground">
                            {children}
                          </td>
                        );
                      }
                    }}
                  >
                    {aiInsights}
                  </ReactMarkdown>
                </div>
              ) : (
                <div className="text-sm text-muted-foreground text-center py-8">
                  <p className="mb-4">📅 还没有日程安排</p>
                  <p>添加待办事项后，点击"生成日程"按钮，AI将为您智能规划一天的时间。</p>
                </div>
              )}
            </div>
          )}

          </div>
      </main>
    </div>
  );
}

