import subprocess
import sys
import os

VENV_DIR = ".venv"
REQUIREMENTS_FILE = "requirements.txt"


"""
运行命令：
deactivate  # 退出虚拟环境
.\.venv\Scripts\Activate.ps1  # 激活虚拟环境(powershell)
uvicorn main:app --reload  # 启动服务器
"""

def run_command(cmd, cwd=None):
    """运行命令并打印输出"""
    print(f"运行: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"错误: {result.stderr}")
        sys.exit(result.returncode)
    print(result.stdout)
    return result

def create_venv():
    """创建虚拟环境"""
    if os.path.exists(VENV_DIR):
        print(f"虚拟环境 '{VENV_DIR}' 已存在。")
    else:
        print("正在创建虚拟环境...")
        run_command([sys.executable, "-m", "venv", VENV_DIR])

def get_venv_python():
    """获取虚拟环境中的 Python 可执行文件路径"""
    if sys.platform == "win32":
        python_path = os.path.join(VENV_DIR, "Scripts", "python.exe")
    else:
        python_path = os.path.join(VENV_DIR, "bin", "python")
    if not os.path.exists(python_path):
        print(f"未找到虚拟环境中的 Python: {python_path}")
        sys.exit(1)
    return python_path

def install_requirements(python_path):
    """安装 requirements.txt 中的包"""
    if not os.path.exists(REQUIREMENTS_FILE):
        print(f"'{REQUIREMENTS_FILE}' 不存在，将创建空文件。")
        with open(REQUIREMENTS_FILE, "w") as f:
            pass
    print("正在安装依赖...")
    run_command([python_path, "-m", "pip", "install", "-r", REQUIREMENTS_FILE])

def update_requirements(python_path):
    """更新 requirements.txt 为当前环境的包列表"""
    print("正在更新 requirements.txt...")
    result = run_command([python_path, "-m", "pip", "freeze"])
    with open(REQUIREMENTS_FILE, "w") as f:
        f.write(result.stdout)
    print(f"'{REQUIREMENTS_FILE}' 已更新。")

def main():
    create_venv()
    python_path = get_venv_python()
    install_requirements(python_path)
    update_requirements(python_path)
    print("\n环境设置完成！")
    print("要激活虚拟环境，请运行：")
    if sys.platform == "win32":
        print(f"    {VENV_DIR}\\Scripts\\activate")
    else:
        print(f"    source {VENV_DIR}/bin/activate")

if __name__ == "__main__":
    main()