#!/usr/bin/env python3
"""启动实盘交易"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

def main():
    print("实盘交易启动... (需要API密钥配置)")
    print("警告: 请确保已充分回测并配置好风控参数")

if __name__ == "__main__":
    main()
