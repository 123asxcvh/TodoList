"use client";

import { useState, useEffect, useRef } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Brain, User, Plus, Trash2, Sparkles, MessageSquare, Hash, Calendar, Heart, BookOpen, Coffee } from "lucide-react";
import { toast } from "sonner";
import { api, MemoryRequest, ChatHistoryResponse, DiaryEntry, AddDiaryRequest, DiaryResponse, DiaryStatistics } from "@/lib/api";
import { useAsyncChat, ChatMessage as AsyncChatMessage } from "../app/useAsyncChat";

interface Memory {
  id?: string;
  memory?: string;
  content?: string;
  category?: string;
  similarity?: number;
  created_at?: string;
  metadata?: any;
  score?: number;
}

interface ChatMessage {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: string;
  memories_used?: number;
  isError?: boolean; // 错误消息标记
}

// 辅助函数
const getMoodEmoji = (mood: string) => {
  const moodEmojis: { [key: string]: string } = {
    happy: "😊",
    neutral: "😐",
    sad: "😢",
    excited: "🎉",
    anxious: "😰",
    grateful: "🙏",
    tired: "😴"
  };
  return moodEmojis[mood] || "😐";
};

const getMoodLabel = (mood: string) => {
  const moodLabels: { [key: string]: string } = {
    happy: "开心",
    neutral: "平静",
    sad: "难过",
    excited: "兴奋",
    anxious: "焦虑",
    grateful: "感恩",
    tired: "疲惫"
  };
  return moodLabels[mood] || "平静";
};

const getMemoryCategoryLabel = (category: string) => {
  const categoryLabels: { [key: string]: string } = {
    diary: "日记",
    task_management: "任务管理",
    work_preference: "工作偏好",
    general: "通用",
    work: "工作",
    personal: "个人",
    learning: "学习",
    goal: "目标"
  };
  return categoryLabels[category] || category;
};


const MemoryManager = ({ userId }: { userId: string }) => {
  const [memories, setMemories] = useState<Memory[]>([]);
  const [diaries, setDiaries] = useState<DiaryEntry[]>([]);
  const [diaryStats, setDiaryStats] = useState<DiaryStatistics | null>(null);
  const [showDiarySection, setShowDiarySection] = useState(false);
  const [newDiary, setNewDiary] = useState({ content: "", mood: "neutral", tags: [] as string[] });
  const [userProfile, setUserProfile] = useState({
    content: "",
    category: "preferences",
    tags: [] as string[]
  });
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
  const [chatInput, setChatInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [collectionInfo, setCollectionInfo] = useState<any>(null);
  const chatScrollAreaRef = useRef<HTMLDivElement>(null);

  // 异步聊天Hook
  const { sendMessage: sendAsyncMessage } = useAsyncChat(userId);

  // 自动滚动到最新消息
  const scrollToBottom = () => {
    if (chatScrollAreaRef.current) {
      const scrollElement = chatScrollAreaRef.current.querySelector('[data-radix-scroll-area-viewport]');
      if (scrollElement) {
        setTimeout(() => {
          scrollElement.scrollTop = scrollElement.scrollHeight;
        }, 100); // 稍微延迟以确保DOM已更新
      }
    }
  };

  // 监听消息变化并自动滚动
  useEffect(() => {
    scrollToBottom();
  }, [chatMessages]);

  // 当AI对话标签变为活动状态时滚动到底部
  const handleTabChange = (value: string) => {
    if (value === "ai") {
      // 延迟滚动以确保内容已完全渲染
      setTimeout(() => {
        scrollToBottom();
      }, 200);
    }
  };

  useEffect(() => {
    loadMemories();
    loadDiaries();
    loadDiaryStatistics();
    loadChatHistory();
  }, [userId]);

  const loadMemories = async () => {
    try {
      console.log("🔍 开始加载记忆，userId:", userId);
      const result = await api.getMemories(userId);
      console.log("📥 API响应:", result);

      if (result.success && (result as any).data && (result as any).data.recent_memories) {
        console.log("✅ 找到记忆数量:", (result as any).data.recent_memories.length);
        setMemories((result as any).data.recent_memories);
        setCollectionInfo({
          collection_name: (result as any).data.collection_name,
          count: (result as any).data.count || 0
        });
      } else {
        console.log("❌ 没有找到记忆或加载失败");
        console.log("📊 完整响应:", result);
      }
    } catch (error) {
      console.log("⚠️ 加载记忆失败:", error);
    }
  };

  const loadChatHistory = async () => {
    try {
      const result: ChatHistoryResponse = await api.getChatHistory(userId, 50);
      if (result.success && result.data && result.data.history) {
        // Convert history messages to ChatMessage format
        const formattedHistory: ChatMessage[] = result.data.history.map(msg => ({
          id: msg.id,
          type: msg.type as 'user' | 'assistant',
          content: msg.content,
          timestamp: msg.timestamp,
          memories_used: msg.memories_used
        }));
        // Sort by timestamp (oldest first) to show conversation in chronological order
        const sortedHistory = formattedHistory.sort((a, b) =>
          new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime()
        );
        setChatMessages(sortedHistory);

        // 在设置完消息后滚动到底部
        setTimeout(() => {
          scrollToBottom();
        }, 300); // 稍微更长的延迟以确保聊天界面完全渲染
      }
    } catch (error) {
      console.log("加载对话历史失败:", error);
    }
  };

  const loadDiaries = async () => {
    try {
      console.log("📖 开始加载日记，userId:", userId);
      const result: DiaryResponse = await api.getDiaries(userId, 20);
      console.log("📥 日记API响应:", result);

      if (result.success && result.data && Array.isArray(result.data)) {
        console.log("✅ 找到日记数量:", result.data.length);
        setDiaries(result.data as DiaryEntry[]);
      } else {
        console.log("❌ 没有找到日记或加载失败");
        setDiaries([]);
      }
    } catch (error) {
      console.log("⚠️ 加载日记失败:", error);
      setDiaries([]);
    }
  };

  const loadDiaryStatistics = async () => {
    try {
      const result = await api.getDiaryStatistics(userId);
      if (result.success && result.data) {
        setDiaryStats(result.data);
      }
    } catch (error) {
      console.log("加载日记统计失败:", error);
    }
  };

  const handleClearChatHistory = async () => {
    if (!confirm("确定要清空所有对话历史吗？此操作无法撤销。")) {
      return;
    }

    try {
      const result = await api.clearChatHistory(userId);
      if (result.success) {
        setChatMessages([]);
        toast.success("对话历史已清空");
      } else {
        toast.error("清空对话历史失败");
      }
    } catch (error) {
      toast.error("清空对话历史时出错");
      console.error(error);
    }
  };

  const handleAddDiary = async () => {
    if (!newDiary.content.trim()) {
      toast.error("请输入日记内容");
      return;
    }

    setLoading(true);
    try {
      const diaryRequest: AddDiaryRequest = {
        content: newDiary.content,
        mood: newDiary.mood,
        tags: newDiary.tags
      };

      const result: DiaryResponse = await api.addDiary(diaryRequest, userId);
      if (result.success) {
        toast.success("日记保存成功");
        setNewDiary({ content: "", mood: "neutral", tags: [] });
        await loadDiaries();
        await loadDiaryStatistics();
      } else {
        toast.error("保存日记失败");
      }
    } catch (error) {
      toast.error("保存日记时出错");
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteDiary = async (diaryId: string) => {
    if (!diaryId) {
      toast.error("日记ID无效，无法删除");
      return;
    }

    try {
      const result = await api.deleteDiary(diaryId, userId);
      if (result.success) {
        toast.success("日记删除成功");
        await loadDiaries();
        await loadDiaryStatistics();
      } else {
        toast.error("删除日记失败");
      }
    } catch (error) {
      toast.error("删除日记时出错");
      console.error("删除日记失败:", error);
    }
  };

  const handleAddUserProfile = async () => {
    if (!userProfile.content.trim()) {
      toast.error("请输入内容");
      return;
    }

    setLoading(true);
    try {
      const categoryLabels = {
        preferences: "偏好",
        habits: "习惯",
        goals: "目标",
        values: "价值观",
        interests: "兴趣爱好",
        thoughts: "想法观点",
        other: "其他"
      };

      const request: MemoryRequest = {
        user_id: userId,
        content: userProfile.content,
        category: "user_profile",
        metadata: {
          profile_category: userProfile.category,
          profile_category_label: categoryLabels[userProfile.category] || userProfile.category,
          tags: userProfile.tags,
          type: "user_profile",
          created_at: new Date().toISOString(),
          source: "user_input"
        }
      };

      const result = await api.addMemory(request);
      if (result.success) {
        toast.success("用户画像已保存");
        setUserProfile({
          content: "",
          category: "preferences",
          tags: []
        });
        await loadMemories(); // 重新加载记忆列表
      } else {
        toast.error("保存失败");
      }
    } catch (error) {
      toast.error("保存用户画像时出错");
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async () => {
    if (!chatInput.trim()) {
      toast.error("请输入消息");
      return;
    }

    setLoading(true);
    const userMessage: ChatMessage = {
      id: `msg-${Date.now()}-${Math.random().toString(36).slice(2, 11)}`,
      type: 'user',
      content: chatInput.trim(),
      timestamp: new Date().toISOString()
    };

    // Add user message to chat
    setChatMessages(prev => [...prev, userMessage]);
    const messageToSend = chatInput.trim();
    setChatInput(""); // Clear input immediately

    // 不再添加临时消息，直接发送

    // 使用异步聊天
    sendAsyncMessage(messageToSend, (assistantMessage: AsyncChatMessage) => {
      // 添加AI回复（可能是正常回复或错误消息）
      const formattedMessage: ChatMessage = {
        id: assistantMessage.id,
        type: assistantMessage.type,
        content: assistantMessage.content,
        timestamp: assistantMessage.timestamp,
        memories_used: assistantMessage.memories_used,
        isError: assistantMessage.isError
      };

      setChatMessages(prev => [...prev, formattedMessage]);
      setLoading(false);
    });

    // 注意：不在这里调用setLoading(false)，因为它会在回调中处理
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const [deletingMemoryId, setDeletingMemoryId] = useState<string | null>(null);

  const handleDeleteMemory = async (memoryId: string) => {
    if (!memoryId || memoryId.startsWith('index-')) {
      toast.error("记忆ID无效，无法删除");
      return;
    }

    // 防止重复删除
    if (deletingMemoryId === memoryId) {
      return;
    }

    setDeletingMemoryId(memoryId);

    try {
      const result = await api.deleteMemory(memoryId, userId);
      if (result.success) {
        toast.success("记忆删除成功");
        await loadMemories(); // 重新加载记忆列表
      } else {
        toast.error("删除记忆失败");
      }
    } catch (error) {
      toast.error("删除记忆时出错");
      console.error("删除记忆失败:", error);
    } finally {
      setDeletingMemoryId(null);
    }
  };

  
  const formatDate = (dateString?: string) => {
    if (!dateString) return "未知时间";
    return new Date(dateString).toLocaleString('zh-CN');
  };

  const getCategoryColor = (category: string) => {
    const colors: Record<string, string> = {
      general: "bg-gray-100 text-gray-800",
      work: "bg-blue-100 text-blue-800",
      personal: "bg-green-100 text-green-800",
      learning: "bg-purple-100 text-purple-800",
      goal: "bg-orange-100 text-orange-800"
    };
    return colors[category] || colors.general;
  };

  
  return (
    <div className="space-y-6 p-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Brain className="h-6 w-6 text-blue-600" />
          <h2 className="text-2xl font-bold">记忆管理</h2>
        </div>
        {collectionInfo && (
          <div className="text-sm text-gray-500">
            <Badge variant="outline">
              {collectionInfo.collection_name} ({memories.length} 条记忆)
            </Badge>
          </div>
        )}
      </div>

      <Tabs defaultValue="memories" className="w-full" onValueChange={handleTabChange}>
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="memories">记忆列表</TabsTrigger>
          <TabsTrigger value="add">写日记</TabsTrigger>
          <TabsTrigger value="search">用户画像</TabsTrigger>
          <TabsTrigger value="ai">AI对话</TabsTrigger>
        </TabsList>

        <TabsContent value="memories" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <MessageSquare className="h-5 w-5" />
                  <span>我的记忆 ({memories.length} 条)</span>
                </div>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={loadMemories}
                  className="text-blue-600 hover:text-blue-700"
                >
                  刷新列表
                </Button>
              </CardTitle>
              <CardDescription>
                查看和管理您的所有记忆 - 点击记忆可查看完整内容
              </CardDescription>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-96">
                <div className="space-y-3">
                  {memories.length === 0 ? (
                    <div className="text-center py-8 text-gray-500">
                      <Brain className="h-12 w-12 mx-auto mb-4 opacity-50" />
                      <p>暂无记忆，开始记录您的第一条日记吧！</p>
                      <p className="text-sm mt-2">切换到"写日记"标签页开始记录今天的心情和想法</p>
                    </div>
                  ) : (
                    memories.map((memory, index) => {
                      const memoryText = memory.memory || memory.content || "";

                      return (
                        <Card key={memory.id || index} className="p-4 hover:shadow-md transition-shadow">
                          <div className="flex justify-between items-start space-x-4">
                            <div className="flex-1 min-w-0">
                              {/* 记忆头部信息 */}
                              <div className="flex items-center flex-wrap gap-2 mb-3">
                                {memory.category && (
                                  <Badge className={getCategoryColor(memory.category)}>
                                    {getMemoryCategoryLabel(memory.category)}
                                  </Badge>
                                )}
                                <Badge variant="outline" className="flex items-center gap-1">
                                  <Hash className="h-3 w-3" />
                                  ID: {memory.id || `index-${index}`}
                                </Badge>
                                <div className="flex items-center gap-1 text-xs text-gray-500">
                                  <Calendar className="h-3 w-3" />
                                  {formatDate(memory.created_at)}
                                </div>
                                {memory.metadata && Object.keys(memory.metadata).length > 0 && (
                                  <Badge variant="secondary" className="text-xs">
                                    有元数据
                                  </Badge>
                                )}
                              </div>

                              {/* 记忆内容 */}
                              <div className="bg-gray-50 rounded p-3 mb-3">
                                <p className="text-gray-800 leading-relaxed text-sm break-words">
                                  {memoryText}
                                </p>
                              </div>

                              {/* 相似度分数（仅在搜索结果中显示） */}
                              {(memory.similarity || memory.score) && (memory.similarity !== 0 && memory.score !== 0) && (
                                <div className="text-xs text-gray-500 mb-2">
                                  相似度分数: {((memory.similarity || memory.score || 0) * 100).toFixed(1)}%
                                </div>
                              )}

                              {/* 元数据显示 */}
                              {memory.metadata && Object.keys(memory.metadata).length > 0 && (
                                <details className="text-xs">
                                  <summary className="cursor-pointer text-blue-600 hover:text-blue-800">
                                    查看元数据
                                  </summary>
                                  <pre className="mt-1 p-2 bg-gray-100 rounded text-xs overflow-x-auto">
                                    {JSON.stringify(memory.metadata, null, 2)}
                                  </pre>
                                </details>
                              )}
                            </div>

                            {/* 操作按钮 */}
                            <div className="flex flex-col gap-2">
                              {memory.id && !memory.id.startsWith('index-') && (
                                <Button
                                  variant="ghost"
                                  size="sm"
                                  onClick={() => handleDeleteMemory(memory.id!)}
                                  disabled={deletingMemoryId === memory.id}
                                  className="text-red-500 hover:text-red-700 hover:bg-red-50 disabled:opacity-50"
                                  title="删除这条记忆"
                                >
                                  {deletingMemoryId === memory.id ? (
                                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-red-500"></div>
                                  ) : (
                                    <Trash2 className="h-4 w-4" />
                                  )}
                                </Button>
                              )}
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => navigator.clipboard.writeText(memoryText)}
                                className="text-blue-500 hover:text-blue-700 hover:bg-blue-50"
                                title="复制记忆内容"
                              >
                                <MessageSquare className="h-4 w-4" />
                              </Button>
                            </div>
                          </div>
                        </Card>
                      );
                    })
                  )}
                </div>
              </ScrollArea>

              {/* 统计信息 */}
              {memories.length > 0 && (
                <div className="mt-4 pt-4 border-t">
                  <div className="flex justify-between items-center text-sm text-gray-600">
                    <span>总计: {memories.length} 条记忆</span>
                    <span>
                      {collectionInfo?.collection_name || "未知集合"}
                    </span>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="add" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Plus className="h-5 w-5" />
                <span>写日记</span>
              </CardTitle>
              <CardDescription>
                记录今天的心情、想法和重要时刻 - 您的日记将安全保存在记忆库中
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="mood">今天的心情如何？</Label>
                <Select
                  value={newDiary.mood}
                  onValueChange={(value) => setNewDiary({ ...newDiary, mood: value })}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="选择心情" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="happy">😊 开心</SelectItem>
                    <SelectItem value="neutral">😐 平静</SelectItem>
                    <SelectItem value="sad">😢 难过</SelectItem>
                    <SelectItem value="excited">🎉 兴奋</SelectItem>
                    <SelectItem value="anxious">😰 焦虑</SelectItem>
                    <SelectItem value="grateful">🙏 感恩</SelectItem>
                    <SelectItem value="tired">😴 疲惫</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div>
                <Label htmlFor="content">日记内容 *</Label>
                <Textarea
                  id="content"
                  placeholder="记录今天发生的事情、你的想法、感受或任何想要记住的时刻..."
                  value={newDiary.content}
                  onChange={(e) => setNewDiary({ ...newDiary, content: e.target.value })}
                  className="min-h-40"
                />
                <div className="text-xs text-gray-500 mt-1">
                  {newDiary.content.length} 字符
                </div>
              </div>

              <div>
                <Label htmlFor="tags">标签 (可选)</Label>
                <Input
                  id="tags"
                  placeholder="输入标签，用逗号分隔，例如：工作,学习,生活"
                  value={newDiary.tags.join(', ')}
                  onChange={(e) => setNewDiary({
                    ...newDiary,
                    tags: e.target.value.split(',').map(tag => tag.trim()).filter(tag => tag)
                  })}
                />
                <div className="text-xs text-gray-500 mt-1">
                  标签有助于以后快速找到相关日记
                </div>
              </div>

              {/* 预览区域 */}
              {newDiary.content.trim() && (
                <div className="bg-purple-50 border border-purple-200 rounded p-4">
                  <Label className="text-sm text-purple-800 font-medium">日记预览</Label>
                  <div className="mt-2">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="text-lg">{getMoodEmoji(newDiary.mood)}</span>
                      <span className="text-sm font-medium">{getMoodLabel(newDiary.mood)}</span>
                      <span className="text-xs text-gray-500">
                        {new Date().toLocaleDateString('zh-CN')}
                      </span>
                    </div>
                    <p className="text-sm text-gray-800 whitespace-pre-wrap">{newDiary.content}</p>
                    {newDiary.tags.length > 0 && (
                      <div className="flex gap-1 mt-2">
                        {newDiary.tags.map((tag, index) => (
                          <span key={index} className="px-2 py-1 bg-purple-100 text-purple-800 text-xs rounded-full">
                            #{tag}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              )}

              <div className="flex gap-2">
                <Button
                  onClick={handleAddDiary}
                  disabled={loading || !newDiary.content.trim()}
                  className="flex-1 bg-purple-600 hover:bg-purple-700"
                >
                  {loading ? "保存中..." : "保存日记"}
                </Button>
                <Button
                  variant="outline"
                  onClick={() => setNewDiary({ content: "", mood: "neutral", tags: [] })}
                  disabled={loading}
                >
                  清空
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="search" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <User className="h-5 w-5" />
                <span>用户画像</span>
              </CardTitle>
              <CardDescription>
                记录您的偏好、习惯、目标和想法，帮助AI更好地了解您
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* 分类选择 */}
              <div>
                <Label htmlFor="profile-category">信息分类</Label>
                <Select value={userProfile.category} onValueChange={(value) => setUserProfile(prev => ({ ...prev, category: value }))}>
                  <SelectTrigger>
                    <SelectValue placeholder="选择分类" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="preferences">
                      <div className="flex items-center space-x-2">
                        <Heart className="h-4 w-4" />
                        <span>偏好</span>
                      </div>
                    </SelectItem>
                    <SelectItem value="habits">
                      <div className="flex items-center space-x-2">
                        <Coffee className="h-4 w-4" />
                        <span>习惯</span>
                      </div>
                    </SelectItem>
                    <SelectItem value="goals">
                      <div className="flex items-center space-x-2">
                        <BookOpen className="h-4 w-4" />
                        <span>目标</span>
                      </div>
                    </SelectItem>
                    <SelectItem value="values">
                      <div className="flex items-center space-x-2">
                        <Brain className="h-4 w-4" />
                        <span>价值观</span>
                      </div>
                    </SelectItem>
                    <SelectItem value="interests">
                      <div className="flex items-center space-x-2">
                        <Sparkles className="h-4 w-4" />
                        <span>兴趣爱好</span>
                      </div>
                    </SelectItem>
                    <SelectItem value="thoughts">
                      <div className="flex items-center space-x-2">
                        <MessageSquare className="h-4 w-4" />
                        <span>想法观点</span>
                      </div>
                    </SelectItem>
                    <SelectItem value="other">
                      <div className="flex items-center space-x-2">
                        <Hash className="h-4 w-4" />
                        <span>其他</span>
                      </div>
                    </SelectItem>
                  </SelectContent>
                </Select>
              </div>

              {/* 内容输入 */}
              <div>
                <Label htmlFor="profile-content">内容描述</Label>
                <Textarea
                  id="profile-content"
                  placeholder="详细描述您的偏好、习惯、想法等..."
                  value={userProfile.content}
                  onChange={(e) => setUserProfile(prev => ({ ...prev, content: e.target.value }))}
                  className="min-h-32"
                />
                <p className="text-xs text-gray-500 mt-1">
                  例如：我喜欢早上工作，晚上休息；我重视效率和质量；我的目标是学习新技能等
                </p>
              </div>

              {/* 标签输入 */}
              <div>
                <Label htmlFor="profile-tags">标签 (可选)</Label>
                <Input
                  id="profile-tags"
                  placeholder="输入标签，用逗号分隔 (如：工作,生活,学习)"
                  value={userProfile.tags.join(', ')}
                  onChange={(e) => setUserProfile(prev => ({
                    ...prev,
                    tags: e.target.value.split(',').map(tag => tag.trim()).filter(tag => tag)
                  }))}
                />
              </div>

              {/* 保存按钮 */}
              <Button
                onClick={handleAddUserProfile}
                disabled={loading || !userProfile.content.trim()}
                className="w-full"
              >
                {loading ? "保存中..." : "保存到用户画像"}
              </Button>

              {/* 提示信息 */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <div className="flex items-start space-x-2">
                  <Brain className="h-5 w-5 text-blue-600 mt-0.5" />
                  <div className="text-sm text-blue-800">
                    <p className="font-medium mb-1">为什么需要用户画像？</p>
                    <p className="text-blue-700">
                      通过记录您的个人信息，AI可以更准确地理解您的偏好和需求，
                      提供更个性化的建议和回复。这些信息将被安全地保存在您的记忆库中。
                    </p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="ai" className="space-y-4">
          <Card className="h-[85vh] flex flex-col min-h-[600px]">
            <CardHeader className="pb-4">
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <MessageSquare className="h-5 w-5" />
                  <span>AI智能对话 ({chatMessages.length} 条消息)</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={loadChatHistory}
                    className="text-blue-600 hover:text-blue-700"
                  >
                    刷新对话
                  </Button>
                  {chatMessages.length > 0 && (
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={handleClearChatHistory}
                      className="text-red-600 hover:text-red-700"
                    >
                      清空历史
                    </Button>
                  )}
                </div>
              </CardTitle>
              <CardDescription>
                与AI助手对话，获取基于您记忆的个性化回复 - 您的对话会自动保存
              </CardDescription>
            </CardHeader>
            <CardContent className="flex-1 flex flex-col space-y-4 min-h-0">
              {/* Chat Messages Area */}
              <ScrollArea
                ref={chatScrollAreaRef}
                className="flex-1 pr-4 border rounded-lg p-4 bg-gray-50"
              >
                <div className="space-y-4">
                  {chatMessages.length === 0 ? (
                    <div className="text-center text-gray-500 py-8">
                      <MessageSquare className="h-12 w-12 mx-auto mb-4 text-gray-300" />
                      <p>开始与AI助手对话吧！</p>
                      <p className="text-sm mt-2">AI会基于您的记忆和任务提供个性化回复</p>
                      <p className="text-xs mt-4 text-gray-400">对话历史已永久保存，刷新页面不会丢失</p>
                    </div>
                  ) : (
                    chatMessages.map((message) => (
                      <div
                        key={message.id}
                        className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
                      >
                        <div
                          className={`max-w-[80%] rounded-lg p-3 ${
                            message.type === 'user'
                              ? 'bg-blue-500 text-white ml-auto'
                              : message.isError
                                ? 'bg-red-50 border border-red-200 text-red-700 ml-auto'
                                : 'bg-white border border-gray-200 text-gray-800'
                          }`}
                        >
                          <div className="whitespace-pre-wrap text-sm">
                            {message.content}
                          </div>
                          <div className={`text-xs mt-2 ${
                            message.type === 'user' ? 'text-blue-100' : 'text-gray-400'
                          }`}>
                            {new Date(message.timestamp).toLocaleTimeString('zh-CN', {
                              hour: '2-digit',
                              minute: '2-digit'
                            })}
                            {message.type === 'assistant' && message.memories_used !== undefined && (
                              <span className="ml-2">
                                📚 使用了{message.memories_used}条记忆
                              </span>
                            )}
                          </div>
                        </div>
                      </div>
                    ))
                  )}
                  {loading && (
                    <div className="flex justify-start">
                      <div className="max-w-[80%] rounded-lg p-3 bg-white border border-gray-200 text-gray-800">
                        <div className="flex items-center space-x-2">
                          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-gray-400"></div>
                          <span className="text-sm">AI正在思考...</span>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              </ScrollArea>

              {/* Chat Input Area */}
              <div className="space-y-2 pt-4 border-t">
                <div className="flex space-x-2">
                  <Textarea
                    value={chatInput}
                    onChange={(e) => setChatInput(e.target.value)}
                    onKeyDown={handleKeyPress}
                    placeholder="输入您的消息... (Enter发送，Shift+Enter换行)"
                    className="flex-1 min-h-[80px] resize-none"
                    disabled={loading}
                  />
                  <Button
                    onClick={handleSendMessage}
                    disabled={loading || !chatInput.trim()}
                    className="self-end"
                  >
                    {loading ? (
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                    ) : (
                      <MessageSquare className="h-4 w-4" />
                    )}
                  </Button>
                </div>
                <p className="text-xs text-gray-500">
                  按 Enter 发送，Shift+Enter 换行
                </p>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* 日记展示区域 - 页面底部的可展开部分 */}
      <div className="border-t bg-white shadow-lg">
        <div
          className="flex items-center justify-between p-4 cursor-pointer hover:bg-gray-50 transition-colors"
          onClick={() => setShowDiarySection(!showDiarySection)}
        >
          <div className="flex items-center space-x-3">
            <BookOpen className="h-5 w-5 text-purple-600" />
            <h3 className="text-lg font-semibold text-gray-800">
              我的日记 ({diaries.length} 条)
            </h3>
            {diaryStats && (
              <div className="flex items-center gap-2 text-sm text-gray-500">
                <span>最近7天: {diaryStats.recent_7_days} 条</span>
                <span>总计: {diaryStats.total_count} 条</span>
              </div>
            )}
          </div>
          <div className="flex items-center space-x-2">
            <Button
              variant="outline"
              size="sm"
              onClick={(e) => {
                e.stopPropagation();
                loadDiaries();
                loadDiaryStatistics();
              }}
              className="text-purple-600 hover:text-purple-700"
            >
              刷新
            </Button>
            <div className={`transform transition-transform ${showDiarySection ? 'rotate-180' : ''}`}>
              <svg className="h-5 w-5 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </div>
          </div>
        </div>

        {showDiarySection && (
          <div className="border-t">
            <ScrollArea className="h-80">
              <div className="p-4 space-y-4">
                {diaries.length === 0 ? (
                  <div className="text-center py-8 text-gray-500">
                    <BookOpen className="h-12 w-12 mx-auto mb-4 opacity-50" />
                    <p>暂无日记，开始记录您的第一条日记吧！</p>
                    <p className="text-sm mt-2">切换到"写日记"标签页开始记录今天的心情和想法</p>
                  </div>
                ) : (
                  diaries.map((diary) => (
                    <Card key={diary.id} className="p-4 hover:shadow-md transition-shadow">
                      <div className="flex justify-between items-start space-x-4">
                        <div className="flex-1 min-w-0">
                          {/* 日记头部信息 */}
                          <div className="flex items-center flex-wrap gap-2 mb-3">
                            <div className="flex items-center gap-1">
                              <span className="text-lg">{getMoodEmoji(diary.mood)}</span>
                              <span className="text-sm font-medium">{getMoodLabel(diary.mood)}</span>
                            </div>
                            <Badge variant="outline" className="flex items-center gap-1">
                              <Calendar className="h-3 w-3" />
                              {diary.date}
                            </Badge>
                            <div className="flex items-center gap-1 text-xs text-gray-500">
                              {new Date(diary.created_at).toLocaleTimeString('zh-CN', {
                                hour: '2-digit',
                                minute: '2-digit'
                              })}
                            </div>
                          </div>

                          {/* 日记内容 */}
                          <div className="bg-purple-50 rounded p-3 mb-3">
                            <p className="text-gray-800 leading-relaxed text-sm break-words whitespace-pre-wrap">
                              {diary.content}
                            </p>
                          </div>

                          {/* 标签 */}
                          {diary.tags.length > 0 && (
                            <div className="flex flex-wrap gap-1 mb-2">
                              {diary.tags.map((tag, index) => (
                                <span key={index} className="px-2 py-1 bg-purple-100 text-purple-800 text-xs rounded-full">
                                  #{tag}
                                </span>
                              ))}
                            </div>
                          )}

                          {/* 更新时间 */}
                          {diary.updated_at && diary.updated_at !== diary.created_at && (
                            <div className="text-xs text-gray-500">
                              更新于: {formatDate(diary.updated_at)}
                            </div>
                          )}
                        </div>

                        {/* 操作按钮 */}
                        <div className="flex flex-col gap-2">
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => navigator.clipboard.writeText(diary.content)}
                            className="text-blue-500 hover:text-blue-700 hover:bg-blue-50"
                            title="复制日记内容"
                          >
                            <MessageSquare className="h-4 w-4" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => handleDeleteDiary(diary.id)}
                            className="text-red-500 hover:text-red-700 hover:bg-red-50"
                            title="删除这条日记"
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                    </Card>
                  ))
                )}
              </div>
            </ScrollArea>

            {/* 统计信息 */}
            {diaries.length > 0 && diaryStats && (
              <div className="border-t p-4 bg-gray-50">
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                  <div className="text-center">
                    <div className="font-semibold text-purple-600">{diaryStats.total_count}</div>
                    <div className="text-gray-500">总日记数</div>
                  </div>
                  <div className="text-center">
                    <div className="font-semibold text-blue-600">{diaryStats.recent_7_days}</div>
                    <div className="text-gray-500">最近7天</div>
                  </div>
                  <div className="text-center">
                    <div className="font-semibold text-green-600">
                      {Object.values(diaryStats.mood_distribution).reduce((a, b) => a + b, 0)}
                    </div>
                    <div className="text-gray-500">心情记录</div>
                  </div>
                  <div className="text-center">
                    <div className="font-semibold text-orange-600">
                      {diaryStats.last_updated ? new Date(diaryStats.last_updated).toLocaleDateString('zh-CN') : '-'}
                    </div>
                    <div className="text-gray-500">最后更新</div>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default MemoryManager;