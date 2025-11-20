import { useState, useEffect, useCallback, useRef } from 'react';
import { api } from '../../lib/api';
import { toast } from 'sonner';

export interface AsyncTaskStatus {
  task_id: string;
  task_type: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
  progress: number;
  result?: any;
  error?: string;
  created_at: string;
  started_at?: string;
  completed_at?: string;
}

export interface UseAsyncAITaskOptions {
  onSuccess?: (result: any) => void;
  onError?: (error: string) => void;
  onProgress?: (progress: number) => void;
  pollInterval?: number; // 轮询间隔，毫秒
  maxRetries?: number; // 最大重试次数
}

export function useAsyncAITask(options: UseAsyncAITaskOptions = {}) {
  const {
    onSuccess,
    onError,
    onProgress,
    pollInterval = 2000, // 默认2秒轮询一次
    maxRetries = 3
  } = options;

  const [currentTask, setCurrentTask] = useState<AsyncTaskStatus | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const pollTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const retryCountRef = useRef(0);

  // 清理轮询
  const clearPoll = useCallback(() => {
    if (pollTimeoutRef.current) {
      clearTimeout(pollTimeoutRef.current);
      pollTimeoutRef.current = null;
    }
  }, []);

  // 轮询任务状态
  const pollTaskStatus = useCallback(async (taskId: string) => {
    try {
      const response = await api.getAsyncTaskStatus(taskId);

      if (response.success) {
        const taskStatus = response.data;
        setCurrentTask(taskStatus);
        setError(null);
        retryCountRef.current = 0; // 重置重试计数

        // 调用进度回调
        if (onProgress) {
          onProgress(taskStatus.progress);
        }

        // 根据状态处理
        if (taskStatus.status === 'completed') {
          setIsLoading(false);
          clearPoll();
          if (onSuccess) {
            onSuccess(taskStatus.result);
          }
          return true; // 任务完成
        } else if (taskStatus.status === 'failed') {
          setIsLoading(false);
          const errorMessage = taskStatus.error || '任务执行失败';
          setError(errorMessage);
          clearPoll();
          if (onError) {
            onError(errorMessage);
          }
          toast.error(`任务失败: ${errorMessage}`);
          return true; // 任务失败
        } else if (taskStatus.status === 'cancelled') {
          setIsLoading(false);
          clearPoll();
          toast.info('任务已取消');
          return true; // 任务取消
        } else {
          // 任务仍在进行中，继续轮询
          return false;
        }
      } else {
        throw new Error('获取任务状态失败');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : '轮询任务状态失败';

      // 重试逻辑
      if (retryCountRef.current < maxRetries) {
        retryCountRef.current++;
        console.warn(`轮询任务状态失败，第${retryCountRef.current}次重试:`, errorMessage);
        return false; // 继续轮询
      } else {
        console.error('轮询任务状态失败，已达到最大重试次数:', errorMessage);
        setIsLoading(false);
        setError(errorMessage);
        clearPoll();
        if (onError) {
          onError(errorMessage);
        }
        toast.error('获取任务状态失败');
        return true; // 停止轮询
      }
    }
  }, [onSuccess, onError, onProgress, maxRetries, clearPoll]);

  // 开始轮询
  const startPolling = useCallback((taskId: string) => {
    clearPoll(); // 先清理之前的轮询

    const poll = async () => {
      const shouldStop = await pollTaskStatus(taskId);
      if (!shouldStop) {
        pollTimeoutRef.current = setTimeout(poll, pollInterval);
      }
    };

    poll(); // 立即执行一次
  }, [pollTaskStatus, clearPoll, pollInterval]);

  // 提交异步日程生成任务
  const generateScheduleAsync = useCallback(async (userId = 'alexwood', query = '') => {
    try {
      setIsLoading(true);
      setError(null);
      setCurrentTask(null);

      const response = await api.submitAsyncSchedule(userId, query);

      if (response.success) {
        const taskId = response.data.task_id;
        toast.success('日程生成任务已提交，正在处理中...');
        startPolling(taskId);
      } else {
        throw new Error('提交任务失败');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : '提交异步日程任务失败';
      setIsLoading(false);
      setError(errorMessage);
      toast.error(errorMessage);
      if (onError) {
        onError(errorMessage);
      }
    }
  }, [startPolling, onError]);

  // 提交通用异步任务
  const submitAsyncTask = useCallback(async (taskType: string, data: any, userId = 'alexwood') => {
    try {
      setIsLoading(true);
      setError(null);
      setCurrentTask(null);

      const response = await api.submitAsyncTask(taskType, data, userId);

      if (response.success) {
        const taskId = response.data.task_id;
        toast.success(`${taskType}任务已提交，正在处理中...`);
        startPolling(taskId);
      } else {
        throw new Error('提交任务失败');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : '提交异步任务失败';
      setIsLoading(false);
      setError(errorMessage);
      toast.error(errorMessage);
      if (onError) {
        onError(errorMessage);
      }
    }
  }, [startPolling, onError]);

  // 取消当前任务
  const cancelCurrentTask = useCallback(async () => {
    if (!currentTask?.task_id) {
      return false;
    }

    try {
      const response = await api.cancelAsyncTask(currentTask.task_id);

      if (response.success) {
        clearPoll();
        setIsLoading(false);
        setCurrentTask(null);
        toast.info('任务已取消');
        return true;
      } else {
        throw new Error('取消任务失败');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : '取消任务失败';
      toast.error(errorMessage);
      return false;
    }
  }, [currentTask, clearPoll]);

  // 获取任务列表
  const getTasks = useCallback(async (userId = 'alexwood', status?: string) => {
    try {
      const response = await api.getAsyncTasks(userId, status);

      if (response.success) {
        return response.data.tasks;
      } else {
        throw new Error('获取任务列表失败');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : '获取任务列表失败';
      toast.error(errorMessage);
      return [];
    }
  }, []);

  // 组件卸载时清理轮询
  useEffect(() => {
    return () => {
      clearPoll();
    };
  }, [clearPoll]);

  return {
    currentTask,
    isLoading,
    error,
    generateScheduleAsync,
    submitAsyncTask,
    cancelCurrentTask,
    getTasks,
    clearPoll
  };
}

// 格式化任务状态为中文
export function formatTaskStatus(status: string): string {
  const statusMap: Record<string, string> = {
    'pending': '等待中',
    'running': '执行中',
    'completed': '已完成',
    'failed': '失败',
    'cancelled': '已取消'
  };
  return statusMap[status] || status;
}

// 格式化任务类型为中文
export function formatTaskType(taskType: string): string {
  const typeMap: Record<string, string> = {
    'ai_schedule': 'AI日程生成',
    'ai_chat': 'AI对话',
    'ai_advice': 'AI建议'
  };
  return typeMap[taskType] || taskType;
}

// 计算任务执行时间
export function getTaskDuration(task: AsyncTaskStatus): string {
  if (!task.started_at) return '未开始';

  const startTime = new Date(task.started_at);
  const endTime = task.completed_at ? new Date(task.completed_at) : new Date();
  const duration = endTime.getTime() - startTime.getTime();

  if (duration < 1000) return '不到1秒';
  if (duration < 60000) return `${Math.floor(duration / 1000)}秒`;
  if (duration < 3600000) return `${Math.floor(duration / 60000)}分钟`;
  return `${Math.floor(duration / 3600000)}小时`;
}