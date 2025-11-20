#!/usr/bin/env python3
"""
功能测试运行器
"""

import sys
import os
import logging
import subprocess
import time
from pathlib import Path

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 测试目录
TEST_DIR = Path(__file__).parent
FUNCTIONAL_DIR = TEST_DIR / "functional"
INTEGRATION_DIR = TEST_DIR / "integration"

# 功能测试列表
FUNCTIONAL_TESTS = [
    ("配置模块", "test_config_module.py"),
    ("工具模块", "test_utils_module.py"),
    ("Mem0服务", "test_mem0_service.py"),
    ("任务管理器", "test_task_manager.py"),
    ("AI聊天机器人", "test_ai_chatbot.py"),
    ("API端点", "test_api_endpoints.py"),
]

# 集成测试列表
INTEGRATION_TESTS = [
    ("任务与Mem0集成", "test_task_mem0_integration.py"),
]


def run_test_file(test_file, test_name, test_dir):
    """运行单个测试文件"""
    test_path = test_dir / test_file

    if not test_path.exists():
        logger.error(f"测试文件不存在: {test_path}")
        return False, "测试文件不存在"

    logger.info(f"开始运行 {test_name} 测试...")
    logger.info(f"测试文件: {test_path}")

    try:
        # 使用subprocess运行测试
        result = subprocess.run(
            [sys.executable, str(test_path)],
            capture_output=True,
            text=True,
            timeout=300  # 5分钟超时
        )

        # 记录输出
        if result.stdout:
            logger.info(f"{test_name} 输出:\n{result.stdout}")
        if result.stderr:
            logger.warning(f"{test_name} 错误输出:\n{result.stderr}")

        if result.returncode == 0:
            logger.info(f"✅ {test_name} 测试通过")
            return True, f"测试通过"
        else:
            logger.error(f"❌ {test_name} 测试失败 (退出码: {result.returncode})")
            return False, f"测试失败 (退出码: {result.returncode})"

    except subprocess.TimeoutExpired:
        logger.error(f"❌ {test_name} 测试超时")
        return False, "测试超时"
    except Exception as e:
        logger.error(f"❌ {test_name} 测试运行异常: {e}")
        return False, f"测试运行异常: {e}"


def run_functional_tests(test_filter=None):
    """运行功能测试"""
    logger.info("=" * 60)
    logger.info("开始运行功能测试")
    logger.info("=" * 60)

    results = []
    total_tests = 0
    passed_tests = 0
    failed_tests = 0

    for test_name, test_file in FUNCTIONAL_TESTS:
        if test_filter and test_filter.lower() not in test_name.lower():
            continue

        total_tests += 1
        success, message = run_test_file(test_file, test_name, FUNCTIONAL_DIR)

        results.append({
            "name": test_name,
            "file": test_file,
            "type": "functional",
            "success": success,
            "message": message
        })

        if success:
            passed_tests += 1
        else:
            failed_tests += 1

        # 在测试之间稍作停顿
        time.sleep(1)

    # 打印总结
    logger.info("=" * 60)
    logger.info("功能测试总结")
    logger.info("=" * 60)
    logger.info(f"总测试数: {total_tests}")
    logger.info(f"通过: {passed_tests}")
    logger.info(f"失败: {failed_tests}")
    logger.info(f"成功率: {(passed_tests/total_tests*100):.1f}%" if total_tests > 0 else "N/A")

    # 显示失败的测试
    failed_results = [r for r in results if not r["success"]]
    if failed_results:
        logger.info("\n失败的测试:")
        for result in failed_results:
            logger.info(f"  - {result['name']}: {result['message']}")

    return results


def run_integration_tests(test_filter=None):
    """运行集成测试"""
    logger.info("=" * 60)
    logger.info("开始运行集成测试")
    logger.info("=" * 60)

    # 检查服务器是否运行
    try:
        import requests
        response = requests.get("http://localhost:8001/api/health", timeout=5)
        if response.status_code != 200:
            logger.error("❌ 后端服务器未正常运行，无法运行集成测试")
            logger.info("请先启动后端服务: python main.py")
            return []
    except:
        logger.error("❌ 无法连接到后端服务器，无法运行集成测试")
        logger.info("请先启动后端服务: python main.py")
        return []

    results = []
    total_tests = 0
    passed_tests = 0
    failed_tests = 0

    for test_name, test_file in INTEGRATION_TESTS:
        if test_filter and test_filter.lower() not in test_name.lower():
            continue

        total_tests += 1
        success, message = run_test_file(test_file, test_name, INTEGRATION_DIR)

        results.append({
            "name": test_name,
            "file": test_file,
            "type": "integration",
            "success": success,
            "message": message
        })

        if success:
            passed_tests += 1
        else:
            failed_tests += 1

        # 在测试之间稍作停顿
        time.sleep(2)

    # 打印总结
    logger.info("=" * 60)
    logger.info("集成测试总结")
    logger.info("=" * 60)
    logger.info(f"总测试数: {total_tests}")
    logger.info(f"通过: {passed_tests}")
    logger.info(f"失败: {failed_tests}")
    logger.info(f"成功率: {(passed_tests/total_tests*100):.1f}%" if total_tests > 0 else "N/A")

    return results


def run_all_tests(test_filter=None):
    """运行所有测试"""
    logger.info("开始运行所有测试...")

    # 运行功能测试
    functional_results = run_functional_tests(test_filter)

    # 运行集成测试
    integration_results = run_integration_tests(test_filter)

    # 合并结果
    all_results = functional_results + integration_results

    # 总体总结
    total_tests = len(all_results)
    passed_tests = len([r for r in all_results if r["success"]])
    failed_tests = len([r for r in all_results if not r["success"]])

    logger.info("=" * 60)
    logger.info("总体测试总结")
    logger.info("=" * 60)
    logger.info(f"总测试数: {total_tests}")
    logger.info(f"通过: {passed_tests}")
    logger.info(f"失败: {failed_tests}")
    logger.info(f"成功率: {(passed_tests/total_tests*100):.1f}%" if total_tests > 0 else "N/A")

    if failed_tests == 0:
        logger.info("🎉 所有测试都通过了！")
    else:
        logger.info(f"⚠️  有 {failed_tests} 个测试失败")

    return all_results


def print_usage():
    """打印使用说明"""
    print("功能测试运行器")
    print()
    print("用法:")
    print("  python run_functional_tests.py [选项]")
    print()
    print("选项:")
    print("  --functional    只运行功能测试")
    print("  --integration  只运行集成测试")
    print("  --filter TEXT  只运行包含指定文本的测试")
    print("  --list          列出所有可用的测试")
    print("  --help          显示此帮助信息")
    print()
    print("示例:")
    print("  python run_functional_tests.py                    # 运行所有测试")
    print("  python run_functional_tests.py --functional        # 只运行功能测试")
    print("  python run_functional_tests.py --integration       # 只运行集成测试")
    print("  python run_functional_tests.py --filter mem0       # 只运行包含'mem0'的测试")


def list_tests():
    """列出所有可用的测试"""
    print("可用的功能测试:")
    for test_name, test_file in FUNCTIONAL_TESTS:
        print(f"  - {test_name}: {test_file}")

    print("\n可用的集成测试:")
    for test_name, test_file in INTEGRATION_TESTS:
        print(f"  - {test_name}: {test_file}")


def main():
    """主函数"""
    # 解析命令行参数
    args = sys.argv[1:]

    if "--help" in args or "-h" in args:
        print_usage()
        return 0

    if "--list" in args:
        list_tests()
        return 0

    # 检查过滤参数
    test_filter = None
    for i, arg in enumerate(args):
        if arg == "--filter" and i + 1 < len(args):
            test_filter = args[i + 1]
            break

    # 运行测试
    try:
        if "--functional" in args:
            results = run_functional_tests(test_filter)
        elif "--integration" in args:
            results = run_integration_tests(test_filter)
        else:
            results = run_all_tests(test_filter)

        # 返回适当的退出码
        failed_count = len([r for r in results if not r["success"]])
        return 1 if failed_count > 0 else 0

    except KeyboardInterrupt:
        logger.info("测试被用户中断")
        return 1
    except Exception as e:
        logger.error(f"测试运行器出现异常: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)