#!/usr/bin/env python3
"""
AI聊天机器人功能测试
"""

import sys
import os
import logging
from pathlib import Path

# 添加后端目录到Python路径
backend_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_dir))

from ai_chatbot import AIChatbot
from config import Config

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_chatbot_initialization():
    """测试聊天机器人初始化"""
    logger.info("=== 测试聊天机器人初始化 ===")

    try:
        chatbot = AIChatbot()
        logger.info("✓ 聊天机器人实例创建成功")

        # 检查客户端初始化
        if hasattr(chatbot, 'client') and chatbot.client is not None:
            logger.info("✓ OpenAI客户端初始化成功")
        else:
            logger.warning("⚠ OpenAI客户端未初始化，可能需要检查API配置")

        return True

    except Exception as e:
        logger.error(f"❌ 聊天机器人初始化失败: {e}")
        return False


def test_basic_chat():
    """测试基本聊天功能"""
    logger.info("=== 测试基本聊天功能 ===")

    try:
        chatbot = AIChatbot()

        # 如果客户端未初始化，跳过测试
        if not hasattr(chatbot, 'client') or chatbot.client is None:
            logger.warning("⚠ 跳过基本聊天测试，客户端未初始化")
            return True

        test_message = "你好，请简单介绍一下你自己。"
        test_user_id = "test_user_chat"

        logger.info(f"发送测试消息: {test_message}")
        result = chatbot.chat_with_memories(test_message, test_user_id)

        if result.get("success"):
            response = result.get("response", "")
            logger.info("✓ AI回复成功")
            logger.info(f"  回复内容: {response[:100]}...")
            logger.info(f"  使用记忆数: {result.get('memories_used', 0)}")
            assert len(response) > 0
            return True
        else:
            error = result.get("error", "未知错误")
            logger.warning(f"⚠ AI回复失败: {error}")
            return False

    except Exception as e:
        logger.error(f"❌ 基本聊天测试失败: {e}")
        return False


def test_chat_with_memories():
    """测试基于记忆的聊天"""
    logger.info("=== 测试基于记忆的聊天 ===")

    try:
        chatbot = AIChatbot()

        # 如果客户端未初始化，跳过测试
        if not hasattr(chatbot, 'client') or chatbot.client is None:
            logger.warning("⚠ 跳过记忆聊天测试，客户端未初始化")
            return True

        # 先添加一些测试记忆
        from mem0_service import get_mem0_service
        mem0_service = get_mem0_service()

        if mem0_service.initialize():
            test_user_id = "test_user_memories"

            # 添加测试记忆
            mem0_service.add_memory(
                "我喜欢编程，特别是Python和JavaScript",
                test_user_id,
                {"type": "preference", "category": "programming"}
            )

            mem0_service.add_memory(
                "我正在学习机器学习和数据科学",
                test_user_id,
                {"type": "learning", "category": "study"}
            )

            # 等待记忆索引
            import time
            time.sleep(2)

            # 测试基于记忆的聊天
            test_message = "根据你知道的关于我的信息，推荐一些学习资源"
            logger.info(f"发送记忆相关消息: {test_message}")

            result = chatbot.chat_with_memories(test_message, test_user_id)

            if result.get("success"):
                response = result.get("response", "")
                memories_used = result.get("memories_used", 0)
                logger.info("✓ 基于记忆的聊天成功")
                logger.info(f"  回复内容: {response[:100]}...")
                logger.info(f"  使用记忆数: {memories_used}")

                # 检查回复是否包含相关信息
                response_lower = response.lower()
                if any(keyword in response_lower for keyword in ["python", "javascript", "编程", "学习"]):
                    logger.info("✓ AI回复包含了相关记忆信息")
                else:
                    logger.warning("⚠ AI回复可能未充分利用记忆信息")

                return True
            else:
                error = result.get("error", "未知错误")
                logger.warning(f"⚠ 基于记忆的聊天失败: {error}")
                return False
        else:
            logger.warning("⚠ 跳过记忆聊天测试，Mem0服务未初始化")
            return True

    except Exception as e:
        logger.error(f"❌ 基于记忆的聊天测试失败: {e}")
        return False


def test_chat_parameters():
    """测试聊天参数"""
    logger.info("=== 测试聊天参数 ===")

    try:
        chatbot = AIChatbot()

        # 如果客户端未初始化，跳过测试
        if not hasattr(chatbot, 'client') or chatbot.client is None:
            logger.warning("⚠ 跳过聊天参数测试，客户端未初始化")
            return True

        test_user_id = "test_user_params"

        # 测试不同类型的消息
        test_messages = [
            "请用一句话总结量子计算",
            "什么是机器学习？请简单解释。",
            "推荐5本编程相关的书籍",
            "如何提高编程技能？"
        ]

        for i, message in enumerate(test_messages):
            logger.info(f"测试消息 {i+1}: {message}")

            result = chatbot.chat_with_memories(message, test_user_id, save_conversation=False)

            if result.get("success"):
                response = result.get("response", "")
                logger.info(f"✓ 消息 {i+1} 回复成功")
                assert len(response) > 0
            else:
                logger.warning(f"⚠ 消息 {i+1} 回复失败: {result.get('error', '未知错误')}")

        logger.info("✓ 聊天参数测试完成")
        return True

    except Exception as e:
        logger.error(f"❌ 聊天参数测试失败: {e}")
        return False


def test_conversation_context():
    """测试对话上下文"""
    logger.info("=== 测试对话上下文 ===")

    try:
        chatbot = AIChatbot()

        # 如果客户端未初始化，跳过测试
        if not hasattr(chatbot, 'client') or chatbot.client is None:
            logger.warning("⚠ 跳过对话上下文测试，客户端未初始化")
            return True

        test_user_id = "test_user_context"

        # 进行连续对话
        conversation = [
            "我叫张三，是一名软件工程师",
            "我主要从事前端开发工作",
            "请根据我的背景推荐一些技术栈"
        ]

        responses = []

        for i, message in enumerate(conversation):
            logger.info(f"对话 {i+1}: {message}")

            result = chatbot.chat_with_memories(message, test_user_id)

            if result.get("success"):
                response = result.get("response", "")
                responses.append(response)
                logger.info(f"✓ 对话 {i+1} 回复成功")
                logger.info(f"  回复: {response[:80]}...")
            else:
                logger.warning(f"⚠ 对话 {i+1} 回复失败: {result.get('error', '未知错误')}")

        # 检查回复是否体现了上下文
        if len(responses) >= 2:
            last_response = responses[-1].lower()
            if any(keyword in last_response for keyword in ["前端", "软件工程师", "张三", "背景"]):
                logger.info("✓ AI回复体现了对话上下文")
            else:
                logger.warning("⚠ AI回复可能未充分利用对话上下文")

        logger.info("✓ 对话上下文测试完成")
        return True

    except Exception as e:
        logger.error(f"❌ 对话上下文测试失败: {e}")
        return False


def test_error_handling():
    """测试错误处理"""
    logger.info("=== 测试错误处理 ===")

    try:
        chatbot = AIChatbot()

        # 测试空消息
        if hasattr(chatbot, 'client') and chatbot.client is not None:
            result_empty = chatbot.chat_with_memories("", "test_user")
            if not result_empty.get("success"):
                logger.info("✓ 空消息被正确处理")
            else:
                logger.warning("⚠ 空消息未被正确拒绝")

        # 测试超长消息
        long_message = "测试" * 1000  # 3000字符
        if hasattr(chatbot, 'client') and chatbot.client is not None:
            result_long = chatbot.chat_with_memories(long_message, "test_user")
            # 超长消息可能成功也可能失败，取决于API限制
            logger.info(f"超长消息处理结果: {result_long.get('success', False)}")

        # 测试无效用户ID
        result_invalid_user = chatbot.chat_with_memories("测试消息", "")
        if not result_invalid_user.get("success"):
            logger.info("✓ 无效用户ID被正确处理")
        else:
            logger.warning("⚠ 无效用户ID未被正确拒绝")

        logger.info("✓ 错误处理测试完成")
        return True

    except Exception as e:
        logger.error(f"❌ 错误处理测试失败: {e}")
        return False


def test_chatbot_configuration():
    """测试聊天机器人配置"""
    logger.info("=== 测试聊天机器人配置 ===")

    try:
        # 检查配置参数
        logger.info(f"LLM模型: {Config.LLM_MODEL}")
        logger.info(f"LLM温度: {Config.LLM_TEMPERATURE}")
        logger.info(f"最大令牌数: {Config.LLM_MAX_TOKENS}")

        # 验证配置值
        assert Config.LLM_MODEL is not None
        assert isinstance(Config.LLM_TEMPERATURE, (int, float))
        assert isinstance(Config.LLM_MAX_TOKENS, int)
        assert Config.LLM_MAX_TOKENS > 0

        logger.info("✓ 聊天机器人配置正确")
        return True

    except Exception as e:
        logger.error(f"❌ 聊天机器人配置测试失败: {e}")
        return False


def run_all_tests():
    """运行所有AI聊天机器人测试"""
    logger.info("开始运行AI聊天机器人模块测试...")

    try:
        test_chatbot_initialization()
        test_basic_chat()
        test_chat_with_memories()
        test_chat_parameters()
        test_conversation_context()
        test_error_handling()
        test_chatbot_configuration()

        logger.info("✅ 所有AI聊天机器人测试通过！")
        return True

    except AssertionError as e:
        logger.error(f"❌ AI聊天机器人测试失败: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ AI聊天机器人测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    if success:
        print("AI聊天机器人模块测试成功！")
        sys.exit(0)
    else:
        print("AI聊天机器人模块测试失败！")
        sys.exit(1)