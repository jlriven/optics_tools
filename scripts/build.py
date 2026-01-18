#!/usr/bin/env python3
"""
光学工具包构建脚本
使用Poetry构建whl包，使用Nuitka编译可执行文件
"""
import os
import subprocess
import sys
from pathlib import Path

def run_command(cmd: str, cwd: str = None) -> bool:
    """运行命令"""
    print(f"Running: {cmd}")
    try:
        result = subprocess.run(
            cmd, 
            shell=True, 
            cwd=cwd,
            capture_output=True, 
            text=True
        )
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(f"Error: {result.stderr}")
        return result.returncode == 0
    except Exception as e:
        print(f"Command failed: {e}")
        return False

def build_wheel():
    """构建wheel包"""
    print("🏗️  Building wheel package...")
    return run_command("poetry build -f wheel")

def build_nuitka():
    """使用Nuitka编译可执行文件"""
    print("⚡ Compiling with Nuitka...")
    
    # 确保dist目录存在
    Path("dist").mkdir(exist_ok=True)
    
    # 编译CLI工具
    cmd = (
        "poetry run python -m nuitka "
        "--standalone "
        "--onefile "
        "--enable-plugin=pyproject-plugin "
        "--output-filename=optics-cli "
        "--output-dir=dist "
        "optics_tools/cli.py"
    )
    success = run_command(cmd)
    
    if not success:
        return False
    
    # 编译GUI工具
    cmd = (
        "poetry run python -m nuitka "
        "--standalone "
        "--onefile "
        "--enable-plugin=pyproject-plugin "
        "--output-filename=optics-gui "
        "--output-dir=dist "
        "optics_tools/gui.py"
    )
    return run_command(cmd)

def main():
    """主函数"""
    print("🚀 Optics Tools Build Script")
    print("=" * 40)
    
    # 检查Poetry是否安装
    if not run_command("poetry --version"):
        print("❌ Poetry not found. Please install Poetry first.")
        return 1
    
    # 检查依赖
    print("\n📦 Installing dependencies...")
    if not run_command("poetry install"):
        print("❌ Failed to install dependencies")
        return 1
    
    # 构建wheel包
    print("\n🏗️  Building wheel package...")
    if not build_wheel():
        print("❌ Failed to build wheel package")
        return 1
    
    # 使用Nuitka编译
    print("\n⚡ Compiling with Nuitka...")
    if not build_nuitka():
        print("❌ Failed to compile with Nuitka")
        return 1
    
    print("\n✅ Build completed successfully!")
    print("📁 Output files:")
    print("  - Wheel: dist/*.whl")
    print("  - CLI executable: dist/optics-cli")
    print("  - GUI executable: dist/optics-gui")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
