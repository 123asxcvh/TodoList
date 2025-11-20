"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Trash2, Calendar as CalendarIcon, RotateCcw, CheckCircle } from "lucide-react";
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
  completed_at?: string;
}

interface CompletedTasksProps {
  tasks: Task[];
  onRestoreTask: (id: string) => void;
  onDeleteTask: (id: string) => void;
}

export const CompletedTasks = ({ tasks, onRestoreTask, onDeleteTask }: CompletedTasksProps) => {
  const [sortBy, setSortBy] = useState<'date' | 'priority'>('date');

  const formatDate = (dateString?: string) => {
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

  // 根据选择的排序方式对任务进行排序
  const sortedTasks = [...tasks].sort((a, b) => {
    if (sortBy === 'date') {
      // 按完成时间排序，最新的在前
      const dateA = a.completed_at ? new Date(a.completed_at).getTime() : 0;
      const dateB = b.completed_at ? new Date(b.completed_at).getTime() : 0;
      return dateB - dateA;
    } else {
      // 按优先级排序
      const priorityWeight = { high: 3, medium: 2, low: 1 };
      return priorityWeight[b.priority] - priorityWeight[a.priority];
    }
  });

  return (
    <div className="space-y-6">
      {/* 头部统计和排序 */}
      <div className="bg-white rounded-xl p-6 shadow-lg border border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-green-100 rounded-lg">
              <CheckCircle className="w-6 h-6 text-green-600" />
            </div>
            <div>
              <h2 className="text-xl font-semibold text-gray-800">已完成事项</h2>
              <p className="text-sm text-gray-500">
                太棒了！你已经完成了 {tasks.length} 个任务
              </p>
            </div>
          </div>

          {/* 排序选项 */}
          <div className="flex items-center gap-2">
            <span className="text-sm text-gray-500">排序方式:</span>
            <div className="flex bg-gray-100 rounded-lg p-1">
              <button
                onClick={() => setSortBy('date')}
                className={cn(
                  "px-3 py-1 text-sm rounded-md transition-colors",
                  sortBy === 'date'
                    ? "bg-white text-gray-900 shadow-sm"
                    : "text-gray-600 hover:text-gray-900"
                )}
              >
                按时间
              </button>
              <button
                onClick={() => setSortBy('priority')}
                className={cn(
                  "px-3 py-1 text-sm rounded-md transition-colors",
                  sortBy === 'priority'
                    ? "bg-white text-gray-900 shadow-sm"
                    : "text-gray-600 hover:text-gray-900"
                )}
              >
                按优先级
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* 已完成任务列表 */}
      {tasks.length > 0 && (
        <div className="grid gap-3">
          {sortedTasks.map((task) => (
            <div
              key={task.id}
              className="bg-white rounded-lg p-4 shadow-md border border-gray-200 opacity-75 hover:opacity-100 transition-opacity group"
            >
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-2">
                    <CheckCircle className="w-4 h-4 text-green-500" />
                    <h4 className="text-base font-medium text-gray-700 line-through">
                      {task.title}
                    </h4>
                    <span className={cn(
                      "px-2 py-1 text-xs rounded-full border opacity-60",
                      getPriorityColor(task.priority)
                    )}>
                      {getPriorityLabel(task.priority)}
                    </span>
                  </div>

                  {task.description && (
                    <p className="text-sm text-gray-500 mb-2 whitespace-pre-wrap line-through">
                      {task.description}
                    </p>
                  )}

                  <div className="flex flex-wrap items-center gap-4 text-xs text-gray-400">
                    <span>预计用时: {task.estimatedTime} 分钟</span>
                    {task.created_at && (
                      <span className="flex items-center gap-1">
                        <CalendarIcon className="w-3 h-3" />
                        创建: {formatDate(task.created_at)}
                      </span>
                    )}
                    {task.due_date && (
                      <span className={cn(
                        "flex items-center gap-1",
                        new Date(task.due_date) < new Date() ? "text-orange-500" : ""
                      )}>
                        <CalendarIcon className="w-3 h-3" />
                        截止: {new Date(task.due_date).toLocaleDateString('zh-CN')}
                        {new Date(task.due_date) < new Date() && " (已过期)"}
                      </span>
                    )}
                    {task.completed_at && (
                      <span className="flex items-center gap-1 text-green-600 font-medium">
                        <CheckCircle className="w-3 h-3" />
                        完成于: {formatDate(task.completed_at)}
                      </span>
                    )}
                  </div>
                </div>

                <div className="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => onRestoreTask(task.id)}
                    className="text-blue-600 hover:text-blue-700 hover:bg-blue-50"
                    title="恢复任务"
                  >
                    <RotateCcw className="w-4 h-4 mr-1" />
                    恢复
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => onDeleteTask(task.id)}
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
      )}

      {/* 空状态 */}
      {tasks.length === 0 && (
        <div className="bg-white rounded-lg p-12 text-center border border-gray-200">
          <div className="text-gray-400 mb-4">
            <div className="w-16 h-16 mx-auto bg-gray-100 rounded-full flex items-center justify-center">
              <CheckCircle className="w-8 h-8 text-gray-400" />
            </div>
          </div>
          <p className="text-gray-500 text-lg">还没有完成的任务</p>
          <p className="text-gray-400 text-sm mt-2">完成一些任务后，它们会显示在这里</p>
        </div>
      )}

      {/* 批量操作 */}
      {tasks.length > 0 && (
        <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
          <div className="flex items-center justify-between">
            <p className="text-sm text-gray-600">
              已完成 {tasks.length} 个任务
            </p>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() => {
                  // 这里可以添加批量恢复功能
                  console.log("批量恢复所有任务");
                }}
                className="text-blue-600 border-blue-200 hover:bg-blue-50"
              >
                <RotateCcw className="w-4 h-4 mr-1" />
                恢复全部
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => {
                  // 这里可以添加批量删除功能
                  console.log("批量删除所有任务");
                }}
                className="text-red-600 border-red-200 hover:bg-red-50"
              >
                <Trash2 className="w-4 h-4 mr-1" />
                清空全部
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};