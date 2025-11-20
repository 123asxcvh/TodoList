"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Plus, CheckCircle2, Trash2, Calendar as CalendarIcon } from "lucide-react";
import { cn } from "@/lib/utils";

export type Priority = "high" | "medium" | "low";

export interface Task {
  id: string;
  title: string;
  priority: Priority;
  estimatedTime: number;
  description?: string;
  completed?: boolean;
  due_date?: string;
  created_at?: string;
}

interface TodoTasksProps {
  tasks: Task[];
  onAddTask: (task: Omit<Task, "id">) => void;
  onCompleteTask: (id: string) => void;
  onRemoveTask: (id: string) => void;
}

export const TodoTasks = ({ tasks, onAddTask, onCompleteTask, onRemoveTask }: TodoTasksProps) => {
  const [newTask, setNewTask] = useState("");
  const [taskDescription, setTaskDescription] = useState("");
  const [dueDate, setDueDate] = useState("");
  const [priority, setPriority] = useState<Priority>("medium");

  const handleAddTask = () => {
    if (!newTask.trim()) return;

    onAddTask({
      title: newTask,
      description: taskDescription.trim() || undefined,
      priority: priority,
      estimatedTime: 30,
      due_date: dueDate || undefined,
      completed: false,
    });

    setNewTask("");
    setTaskDescription("");
    setDueDate("");
    setPriority("medium");
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && e.ctrlKey) {
      handleAddTask();
    }
  };

  const formatDate = (dateString?: string) => {
    if (!dateString) return "";
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit'
    });
  };

  const formatDateTime = (dateString?: string) => {
    if (!dateString) return "";
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const isOverdue = (dueDate?: string, taskId?: string) => {
    if (!dueDate) return false;
    const dueDateObj = new Date(dueDate);
    const today = new Date();
    // 设置今天的时间为00:00:00，这样只有昨天及之前的才算逾期
    today.setHours(0, 0, 0, 0);
    // 只有截止日期小于今天（即昨天及之前）才算逾期
    return dueDateObj < today && !tasks.find(t => t.id === taskId)?.completed;
  };

  const getPriorityColor = (priority: Priority) => {
    switch (priority) {
      case "high": return "text-red-600 bg-red-50 border-red-200";
      case "medium": return "text-yellow-600 bg-yellow-50 border-yellow-200";
      case "low": return "text-green-600 bg-green-50 border-green-200";
      default: return "text-gray-600 bg-gray-50 border-gray-200";
    }
  };

  const getPriorityLabel = (priority: Priority) => {
    switch (priority) {
      case "high": return "高";
      case "medium": return "中";
      case "low": return "低";
      default: return "中";
    }
  };

  
  return (
    <div className="space-y-6">
      {/* 添加待办事项表单 */}
      <div className="bg-white rounded-xl p-6 shadow-lg border border-gray-200">
        <h2 className="text-xl font-semibold mb-4 text-gray-800">添加待办事项</h2>

        {/* 第一行：任务名称、截止日期、优化度、添加按钮 */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3 mb-3">
          <Input
            value={newTask}
            onChange={(e) => setNewTask(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="输入任务名称..."
            className="transition-smooth"
          />

          <Input
            type="date"
            value={dueDate}
            onChange={(e) => setDueDate(e.target.value)}
            className="transition-smooth"
          />

          <Select value={priority} onValueChange={(value: Priority) => setPriority(value)}>
            <SelectTrigger className="transition-smooth">
              <div className={`w-4 h-4 mr-2 rounded-full ${
                priority === "high" ? "bg-red-500" :
                priority === "medium" ? "bg-yellow-500" :
                "bg-green-500"
              }`} />
              <SelectValue placeholder="选择优先级" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="high">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-red-500" />
                  高优先级
                </div>
              </SelectItem>
              <SelectItem value="medium">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-yellow-500" />
                  中优先级
                </div>
              </SelectItem>
              <SelectItem value="low">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-green-500" />
                  低优先级
                </div>
              </SelectItem>
            </SelectContent>
          </Select>

          <Button
            onClick={handleAddTask}
            disabled={!newTask.trim()}
            className="bg-blue-600 hover:bg-blue-700 transition-smooth shadow-md w-full"
          >
            <Plus className="w-4 h-4 mr-1" />
            添加任务
          </Button>
        </div>

        {/* 第二行：任务描述 */}
        <Textarea
          value={taskDescription}
          onChange={(e) => setTaskDescription(e.target.value)}
          placeholder="输入任务描述（可选）..."
          className="min-h-20 transition-smooth"
          onKeyPress={handleKeyPress}
        />
      </div>

      {/* 待办事项列表 */}
      {tasks.length > 0 && (
        <div className="space-y-3">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-gray-700">
              待办事项
              <span className="ml-2 px-2 py-1 bg-blue-100 text-blue-800 text-sm rounded-full">
                {tasks.length}
              </span>
            </h3>
            <div className="text-sm text-gray-500">
              按 Ctrl+Enter 快速添加
            </div>
          </div>

          <div className="grid gap-3">
            {tasks.map((task) => (
              <div
                key={task.id}
                className={cn(
                  "bg-white rounded-lg p-4 shadow-md border transition-all hover:shadow-lg group",
                  isOverdue(task.due_date, task.id) && "border-red-300 bg-red-50"
                )}
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-2">
                      <h4 className="text-base font-medium text-gray-900">{task.title}</h4>
                      <span className={cn(
                        "px-2 py-1 text-xs rounded-full border",
                        getPriorityColor(task.priority)
                      )}>
                        {getPriorityLabel(task.priority)}优先级
                      </span>
                    </div>
                    {task.description && (
                      <p className="text-sm text-gray-600 mb-2 whitespace-pre-wrap">
                        {task.description}
                      </p>
                    )}
                    <div className="flex items-center gap-4 text-xs text-gray-500 mb-2">
                      <span>预计用时: {task.estimatedTime} 分钟</span>
                      {task.created_at && (
                        <span className="flex items-center gap-1">
                          <CalendarIcon className="w-3 h-3" />
                          创建于: {formatDateTime(task.created_at)}
                        </span>
                      )}
                    </div>
                    {task.due_date && (
                      <div className={cn(
                        "text-xs flex items-center gap-1 p-2 rounded-md",
                        isOverdue(task.due_date, task.id)
                          ? "bg-red-50 text-red-600 border border-red-200"
                          : "bg-blue-50 text-blue-600 border border-blue-200"
                      )}>
                        <CalendarIcon className="w-3 h-3" />
                        截止日期: {formatDate(task.due_date)}
                        {isOverdue(task.due_date, task.id) && " ⚠️ 已逾期"}
                      </div>
                    )}
                  </div>

                  <div className="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => onCompleteTask(task.id)}
                      className="text-green-600 hover:text-green-700 hover:bg-green-50"
                      title="标记为完成"
                    >
                      <CheckCircle2 className="w-4 h-4 mr-1" />
                      完成
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => onRemoveTask(task.id)}
                      className="text-red-600 hover:text-red-700 hover:bg-red-50"
                      title="删除任务"
                    >
                      <Trash2 className="w-4 h-4" />
                    </Button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 空状态 */}
      {tasks.length === 0 && (
        <div className="bg-white rounded-lg p-12 text-center border border-gray-200">
          <div className="text-gray-400 mb-4">
            <div className="w-16 h-16 mx-auto bg-gray-100 rounded-full flex items-center justify-center">
              <Plus className="w-8 h-8 text-gray-400" />
            </div>
          </div>
          <p className="text-gray-500 text-lg">还没有待办事项</p>
          <p className="text-gray-400 text-sm mt-2">添加你的第一个任务开始高效的一天吧！</p>
        </div>
      )}
    </div>
  );
};