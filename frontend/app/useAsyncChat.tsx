import { useState, useCallback } from 'react';
import { api } from '../lib/api';
import { toast } from 'sonner';

export interface ChatMessage {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: string;
  memories_used?: number;
  isError?: boolean;
}

export function useAsyncChat(userId = 'alexwood') {
  const [isLoading, setIsLoading] = useState(false);
  const [currentTaskId, setCurrentTaskId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const sendMessage = useCallback(async (message: string, onReceive: (response: ChatMessage) => void) => {
    if (!message.trim()) {
      toast.error('请输入消息');
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      // 提交异步聊天任务
      const response = await api.submitAsyncChat(message, userId);

      if (response.success) {
        const taskId = response.data.task_id;
        setCurrentTaskId(taskId);

        // 轮询任务状态
        const pollTask = async () => {
          try {
            const statusResponse = await api.getAsyncTaskStatus(taskId);

            if (statusResponse.success) {
              const taskStatus = statusResponse.data;

              if (taskStatus.status === 'completed') {
                // 任务完成
                const assistantMessage: ChatMessage = {
                  id: `msg-${Date.now()}-${Math.random().toString(36).slice(2, 11)}`,
                  type: 'assistant',
                  content: taskStatus.result.response,
                  timestamp: taskStatus.result.timestamp,
                  memories_used: taskStatus.result.memories_used
                };

                onReceive(assistantMessage);
                setIsLoading(false);
                setCurrentTaskId(null);
                toast.success(`AI回复成功 (使用了${taskStatus.result.memories_used}条记忆)`);

              } else if (taskStatus.status === 'failed') {
                // 任务失败
                const errorMessage = taskStatus.error || '聊天任务失败';
                const errorMessageChat: ChatMessage = {
                  id: `msg-${Date.now()}-${Math.random().toString(36).slice(2, 11)}`,
                  type: 'assistant',
                  content: `抱歉，回复失败：${errorMessage}`,
                  timestamp: new Date().toISOString(),
                  isError: true
                };

                onReceive(errorMessageChat);
                setError(errorMessage);
                setIsLoading(false);
                setCurrentTaskId(null);
                toast.error(`AI聊天失败: ${errorMessage}`);

              } else if (taskStatus.status === 'running') {
                // 继续轮询
                setTimeout(pollTask, 2000);
              }
            }
          } catch (err) {
            const errorMessage = err instanceof Error ? err.message : '获取任务状态失败';
            const errorMessageChat: ChatMessage = {
              id: `msg-${Date.now()}-${Math.random().toString(36).slice(2, 11)}`,
              type: 'assistant',
              content: `抱歉，获取回复失败：${errorMessage}`,
              timestamp: new Date().toISOString(),
              isError: true
            };

            onReceive(errorMessageChat);
            setError(errorMessage);
            setIsLoading(false);
            setCurrentTaskId(null);
            toast.error(`AI聊天失败: ${errorMessage}`);
          }
        };

        // 开始轮询
        setTimeout(pollTask, 1000);

      } else {
        throw new Error('提交聊天任务失败');
      }

    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : '发送消息失败';
      const errorMessageChat: ChatMessage = {
        id: `msg-${Date.now()}-${Math.random().toString(36).slice(2, 11)}`,
        type: 'assistant',
        content: `抱歉，发送消息失败：${errorMessage}`,
        timestamp: new Date().toISOString(),
        isError: true
      };

      onReceive(errorMessageChat);
      setError(errorMessage);
      setIsLoading(false);
      toast.error(`发送消息失败: ${errorMessage}`);
    }
  }, [userId]);

  const cancelTask = useCallback(async () => {
    if (currentTaskId) {
      try {
        await api.cancelAsyncTask(currentTaskId);
        setCurrentTaskId(null);
        setIsLoading(false);
        toast.info('聊天任务已取消');
      } catch (err) {
        toast.error('取消任务失败');
      }
    }
  }, [currentTaskId]);

  return {
    sendMessage,
    isLoading,
    currentTaskId,
    error,
    cancelTask
  };
}