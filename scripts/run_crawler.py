"""手动触发爬虫"""

import sys
from pathlib import Path

# 将项目根目录加入 sys.path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from scrapy.cmdline import execute


def main():
    execute(["scrapy", "crawl", "weather"])


if __name__ == "__main__":
    main()
