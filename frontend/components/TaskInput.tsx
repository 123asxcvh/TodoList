"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Plus, X, CheckCircle2, Trash2, Calendar as CalendarIcon, Edit } from "lucide-react";
import { cn } from "@/lib/utils";
import { EditTaskDialog } from "./EditTaskDialog";

export type Priority = "high" | "medium" | "low";

export interface Task {
  id: string;
  title: string;
  priority: Priority;
  estimatedTime: number; // in minutes
  description?: string;
  completed?: boolean;
  due_date?: string;
}

interface TaskInputProps {
  onAddTask: (task: Omit<Task, "id">) => void;
  onRemoveTask: (id: string) => void;
  onCompleteTask: (id: string) => void;
  onUpdateTask: (taskId: string, updates: Partial<Task>) => void;
  tasks: Task[];
}

export const TaskInput = ({ onAddTask, onRemoveTask, onCompleteTask, onUpdateTask, tasks }: TaskInputProps) => {
  const [newTask, setNewTask] = useState("");
  const [taskDescription, setTaskDescription] = useState("");
  const [dueDate, setDueDate] = useState("");
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [isEditDialogOpen, setIsEditDialogOpen] = useState(false);

  const handleAddTask = () => {
    if (!newTask.trim()) return;

    onAddTask({
      title: newTask,
      description: taskDescription.trim() || undefined,
      priority: "medium",
      estimatedTime: 30,
      due_date: dueDate || undefined,
      completed: false,
    });

    setNewTask("");
    setTaskDescription("");
    setDueDate("");
  };

  const handleEditTask = (task: Task) => {
    setEditingTask(task);
    setIsEditDialogOpen(true);
  };

  const handleUpdateTask = async (taskId: string, updates: Partial<Task>) => {
    await onUpdateTask(taskId, updates);
  };

  const handleCloseEditDialog = () => {
    setIsEditDialogOpen(false);
    setEditingTask(null);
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

  const isOverdue = (dueDate?: string) => {
    if (!dueDate) return false;
    return new Date(dueDate) < new Date() && !tasks.find(t => t.id === dueDate)?.completed;
  };

  const pendingTasks = tasks.filter(task => !task.completed);
  const completedTasks = tasks.filter(task => task.completed);

  return (
    <div className="space-y-6">
      {/* 添加待办事项表单 */}
      <div className="bg-card rounded-xl p-6 shadow-soft border border-border">
        <h2 className="text-lg font-semibold mb-4 text-foreground">添加待办事项</h2>
        
        {/* 第一行：任务名称、截止日期、添加按钮 */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-3">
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

          <Button 
            onClick={handleAddTask}
            disabled={!newTask.trim()}
            className="bg-gradient-primary hover:opacity-90 transition-smooth shadow-soft w-full"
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
      {pendingTasks.length > 0 && (
        <div className="space-y-3">
          <h3 className="text-sm font-medium text-muted-foreground px-2">
            待办事项 ({pendingTasks.length})
          </h3>
          {pendingTasks.map((task) => (
            <div
              key={task.id}
              className={cn(
                "bg-card rounded-lg p-4 shadow-soft border transition-smooth group",
                isOverdue(task.due_date) && "border-destructive/50 bg-destructive/5"
              )}
            >
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-2">
                    <h4 className="text-sm font-medium text-foreground">{task.title}</h4>
                    {task.due_date && (
                      <span className={cn(
                        "text-xs flex items-center gap-1",
                        isOverdue(task.due_date) 
                          ? "text-destructive" 
                          : "text-muted-foreground"
                      )}>
                        <CalendarIcon className="w-3 h-3" />
                        {formatDate(task.due_date)}
                        {isOverdue(task.due_date) && " (已逾期)"}
                      </span>
                    )}
                  </div>
                  {task.description && (
                    <p className="text-sm text-muted-foreground mb-2 whitespace-pre-wrap">
                      {task.description}
                    </p>
                  )}
                </div>
                
                <div className="flex items-center gap-2">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleEditTask(task)}
                    className="text-blue-600 hover:text-blue-700 hover:bg-blue-50"
                    title="编辑任务"
                  >
                    <Edit className="w-4 h-4" />
                  </Button>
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
                    className="text-destructive hover:text-destructive hover:bg-destructive/10"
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

      {/* 已完成任务列表 */}
      {completedTasks.length > 0 && (
        <div className="space-y-3">
          <h3 className="text-sm font-medium text-muted-foreground px-2">
            已完成 ({completedTasks.length})
          </h3>
          {completedTasks.map((task) => (
            <div
              key={task.id}
              className="bg-card rounded-lg p-4 shadow-soft border border-border opacity-75"
            >
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-2">
                    <h4 className="text-sm font-medium text-foreground line-through">
                      {task.title}
                    </h4>
                    {task.due_date && (
                      <span className="text-xs text-muted-foreground flex items-center gap-1">
                        <CalendarIcon className="w-3 h-3" />
                        {formatDate(task.due_date)}
                      </span>
                    )}
                  </div>
                  {task.description && (
                    <p className="text-sm text-muted-foreground mb-2 whitespace-pre-wrap line-through">
                      {task.description}
                    </p>
                  )}
                </div>
                
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => onRemoveTask(task.id)}
                  className="text-destructive hover:text-destructive hover:bg-destructive/10"
                  title="删除任务"
                >
                  <Trash2 className="w-4 h-4" />
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* 空状态 */}
      {tasks.length === 0 && (
        <div className="bg-card rounded-lg p-12 text-center border border-border">
          <p className="text-muted-foreground">还没有待办事项，开始添加您的第一个任务吧！</p>
        </div>
      )}

      {/* 编辑任务对话框 */}
      <EditTaskDialog
        task={editingTask}
        isOpen={isEditDialogOpen}
        onClose={handleCloseEditDialog}
        onUpdateTask={handleUpdateTask}
      />
    </div>
  );
};
