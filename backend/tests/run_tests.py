#!/usr/bin/env python3
"""
测试运行脚本
提供便捷的测试运行和报告功能
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path


def run_tests(test_type="all", verbose=False, coverage=False):
    """
    运行测试

    Args:
        test_type: 测试类型 (all, mem0, integration, api, config, unit)
        verbose: 是否显示详细输出
        coverage: 是否生成覆盖率报告
    """
    # 获取测试目录
    test_dir = Path(__file__).parent
    backend_dir = test_dir.parent

    # 构建pytest命令
    cmd = ["python", "-m", "pytest"]

    # 根据测试类型选择测试文件
    if test_type == "all":
        cmd.append(str(test_dir))
    elif test_type == "mem0":
        cmd.append(str(test_dir / "test_mem0_client.py"))
    elif test_type == "integration":
        cmd.append(str(test_dir / "test_task_mem0_integration.py"))
    elif test_type == "api":
        cmd.append(str(test_dir / "test_api_endpoints.py"))
    elif test_type == "config":
        cmd.append(str(test_dir / "test_config.py"))
    elif test_type == "unit":
        cmd.append(str(test_dir))
        # 排除集成测试和API测试
        cmd.extend(["-k", "not integration and not api"])
    else:
        print(f"未知的测试类型: {test_type}")
        return False

    # 添加参数
    if verbose:
        cmd.append("-v")
    else:
        cmd.append("-q")

    # 添加覆盖率
    if coverage:
        cmd.extend([
            "--cov=mem0_client",
            "--cov=main",
            "--cov=config",
            "--cov-report=html",
            "--cov-report=term-missing",
            f"--cov-fail-under=80"
        ])

    # 添加测试配置
    cmd.extend([
        "--tb=short",  # 简短的traceback
        "--strict-markers",  # 严格标记
        "--disable-warnings",  # 禁用警告
    ])

    # 设置环境变量
    env = os.environ.copy()
    env["PYTHONPATH"] = str(backend_dir)

    print(f"运行测试命令: {' '.join(cmd)}")
    print(f"工作目录: {backend_dir}")

    try:
        # 切换到后端目录
        os.chdir(backend_dir)

        # 运行测试
        result = subprocess.run(cmd, env=env, capture_output=False)

        return result.returncode == 0

    except Exception as e:
        print(f"运行测试时出错: {e}")
        return False


def check_dependencies():
    """检查测试依赖"""
    required_packages = {
        "pytest": "pytest",
        "pytest_asyncio": "pytest-asyncio",
        "fastapi": "fastapi",
        "mem0": "mem0ai",  # mem0ai包导入为mem0
        "requests": "requests"
    }

    missing_packages = []

    for import_name, package_name in required_packages.items():
        try:
            __import__(import_name)
        except ImportError:
            missing_packages.append(package_name)

    if missing_packages:
        print("缺少以下依赖包:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\n请运行以下命令安装:")
        print(f"pip install {' '.join(missing_packages)}")
        return False

    return True


def show_test_info():
    """显示测试信息"""
    print("TaskMaster AI Backend 测试套件")
    print("=" * 50)
    print()
    print("可用的测试类型:")
    print("  all         - 运行所有测试")
    print("  mem0        - 运行mem0客户端测试")
    print("  integration - 运行任务与mem0集成测试")
    print("  api         - 运行API端点测试")
    print("  config      - 运行配置测试")
    print("  unit        - 运行单元测试（排除集成和API测试）")
    print()
    print("示例:")
    print("  python run_tests.py --type mem0 --verbose")
    print("  python run_tests.py --type api --coverage")
    print("  python run_tests.py --type all")
    print()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="TaskMaster AI Backend 测试运行器")
    parser.add_argument(
        "--type",
        choices=["all", "mem0", "integration", "api", "config", "unit"],
        default="all",
        help="测试类型 (默认: all)"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="详细输出"
    )
    parser.add_argument(
        "--coverage", "-c",
        action="store_true",
        help="生成覆盖率报告"
    )
    parser.add_argument(
        "--info", "-i",
        action="store_true",
        help="显示测试信息"
    )
    parser.add_argument(
        "--check-deps",
        action="store_true",
        help="检查依赖"
    )

    args = parser.parse_args()

    if args.info:
        show_test_info()
        return 0

    if args.check_deps:
        if check_dependencies():
            print("✅ 所有依赖都已安装")
            return 0
        else:
            return 1

    print("TaskMaster AI Backend 测试套件")
    print("=" * 50)

    # 检查依赖
    if not check_dependencies():
        return 1

    print(f"✅ 依赖检查通过")
    print(f"🧪 运行 {args.type} 测试...")

    # 运行测试
    success = run_tests(
        test_type=args.type,
        verbose=args.verbose,
        coverage=args.coverage
    )

    if success:
        print("\n✅ 测试通过!")
        if args.coverage:
            print("📊 覆盖率报告已生成到 htmlcov/ 目录")
    else:
        print("\n❌ 测试失败!")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())