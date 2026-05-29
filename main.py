"""程序入口"""

import sys
import os

# 确保 src 目录在 path 中
sys.path.insert(0, os.path.dirname(__file__))

from src.app import init_app


if __name__ == "__main__":
    sys.exit(init_app())
