#!/usr/bin/env python3
"""
TaskMaster AI 配置管理
"""

from typing import Dict, List, Any


class Config:
    """配置管理类"""

    # 应用配置
    APP_TITLE: str = "TaskMaster AI"
    APP_VERSION: str = "3.0.0"
    DEBUG: bool = True

    # API 服务器配置
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8001
    FRONTEND_URL: str = "http://localhost:8081"

    # API 配置
    API_KEY: str = "sk-mQYk8FHlx47aHiiOTJjGZlMtolVXWZImnAYkLOx3f2HwAsTs"
    BASE_URL: str = "https://api.moonshot.cn/v1"

    # Mem0 API 配置
    MEM0_API_KEY: str = "m0-nAtG7tlM5z0xgFJBjqzW2QfZSfmJ2Vy5X02ILFXY"
    MEM0_ORG_ID: str = "org_uMck3frApjzDIRNWWTDonpG1P0uCTwR4Zssww1N1"
    MEM0_PROJECT_ID: str = "proj_iMUa6EaxDqfRXM8IrRw1LlWuU3ZRjZ0SEjAbpChP"

    # LLM 模型配置
    LLM_MODEL: str = "kimi-k2-turbo-preview"
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 4000

    # 任务管理配置
    TASKS_FILE: str = "tasks.json"
    DEFAULT_USER_ID: str = "alexwood"

    @classmethod
    def get_mem0_client_config(cls) -> Dict[str, str]:
        """获取 Mem0 客户端配置"""
        return {
            "api_key": cls.MEM0_API_KEY,
            "org_id": cls.MEM0_ORG_ID,
            "project_id": cls.MEM0_PROJECT_ID
        }

    
    @classmethod
    def get_cors_origins(cls) -> List[str]:
        """获取CORS允许的源"""
        if cls.DEBUG:
            return [
                "http://localhost:8081",
                "http://127.0.0.1:8081",
                "http://localhost:3000",
                "http://127.0.0.1:3000"
            ]
        return []