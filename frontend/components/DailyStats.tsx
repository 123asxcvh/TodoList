"use client";

import { CheckCircle2, Clock, TrendingUp } from "lucide-react";

interface DailyStatsProps {
  totalTasks: number;
  totalTime: number; // in minutes
  highPriorityCount: number;
}

export const DailyStats = ({ totalTasks, totalTime, highPriorityCount }: DailyStatsProps) => {
  const formatTime = (minutes: number) => {
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    if (hours === 0) return `${mins}分钟`;
    if (mins === 0) return `${hours}小时`;
    return `${hours}小时${mins}分钟`;
  };

  const stats = [
    {
      icon: CheckCircle2,
      label: "任务总数",
      value: totalTasks,
      color: "text-primary",
      bgColor: "bg-primary/10",
    },
    {
      icon: Clock,
      label: "预计耗时",
      value: formatTime(totalTime),
      color: "text-accent",
      bgColor: "bg-accent/10",
    },
    {
      icon: TrendingUp,
      label: "高优先级",
      value: highPriorityCount,
      color: "text-destructive",
      bgColor: "bg-destructive/10",
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
      {stats.map((stat, index) => (
        <div
          key={index}
          className="bg-card rounded-xl p-5 shadow-soft border border-border hover:shadow-medium transition-smooth"
        >
          <div className="flex items-center gap-3">
            <div className={`p-2.5 rounded-lg ${stat.bgColor}`}>
              <stat.icon className={`w-5 h-5 ${stat.color}`} />
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-xs text-muted-foreground mb-0.5">{stat.label}</p>
              <p className="text-lg font-semibold text-foreground truncate">{stat.value}</p>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};


