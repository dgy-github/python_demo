# save as analyze_project.py
import os
from pathlib import Path


def analyze_project(root_dir='.', output_file='project_analysis.txt'):
    ignore = {'.git', '__pycache__', '.venv', 'venv', 'node_modules'}

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("项目结构分析\n")
        f.write("=" * 80 + "\n\n")

        # 1. 目录结构
        f.write("## 目录结构\n\n")
        for root, dirs, files in os.walk(root_dir):
            dirs[:] = [d for d in dirs if d not in ignore]
            level = root.replace(root_dir, '').count(os.sep)
            indent = ' ' * 2 * level
            f.write(f'{indent}{os.path.basename(root)}/\n')
            subindent = ' ' * 2 * (level + 1)
            for file in files:
                f.write(f'{subindent}{file}\n')

        f.write("\n" + "=" * 80 + "\n\n")

        # 2. Python 文件内容
        f.write("## Python 文件内容\n\n")
        for root, dirs, files in os.walk(root_dir):
            dirs[:] = [d for d in dirs if d not in ignore]
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    f.write(f"\n### {filepath}\n")
                    f.write("```python\n")
                    try:
                        with open(filepath, 'r', encoding='utf-8') as pf:
                            f.write(pf.read())
                    except Exception as e:
                        f.write(f"# 读取失败: {e}\n")
                    f.write("\n```\n\n")

        # 3. 配置文件
        f.write("\n" + "=" * 80 + "\n\n")
        f.write("## 配置文件\n\n")
        config_files = ['pyproject.toml', 'requirements.txt', 'setup.py',
                        'setup.cfg', '.env', 'config.py']
        for config in config_files:
            if os.path.exists(config):
                f.write(f"\n### {config}\n")
                f.write("```\n")
                try:
                    with open(config, 'r', encoding='utf-8') as cf:
                        f.write(cf.read())
                except Exception as e:
                    f.write(f"# 读取失败: {e}\n")
                f.write("\n```\n\n")


if __name__ == "__main__":
    analyze_project()
    print("✓ 分析完成！请查看 project_analysis.txt")
    print("  将此文件内容复制给 AI 助手进行深度分析")
