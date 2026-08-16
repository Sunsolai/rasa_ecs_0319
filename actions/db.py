# pip install pymysql sqlacodegen
import os
import subprocess
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
except ImportError:
    pass

# 创建数据库引擎（敏感信息从环境变量读取，勿写入仓库）
db_host = os.getenv("DB_HOST", "localhost")
db_port = int(os.getenv("DB_PORT", "3306"))
db_name = os.getenv("DB_NAME", "ecs")
db_user_name = os.getenv("DB_USER", "root")
db_password = os.getenv("DB_PASSWORD", "")
url = f"mysql+pymysql://{db_user_name}:{db_password}@{db_host}:{db_port}/{db_name}?charset=utf8"

# 配置会话工厂
engine = create_engine(url)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

if __name__ == "__main__":

    def export_db_table_class(run=False):
        """将数据库表映射为Python类"""
        if not run:
            return
        output_path = "db_table_class.py"

        cmd = ["python", "-m", "sqlacodegen", url]

        # 1. 运行子进程时，使用 gbk 解码系统的输出
        result = subprocess.run(cmd, capture_output=True, text=True)

        # 2. 写入文件时，依然建议用 utf-8，以便跨平台兼容
        with open(output_path, "w", encoding="utf-8") as f:
            if result.stdout:
                f.write(result.stdout)
            else:
                print("警告：子进程没有输出任何内容")

    export_db_table_class(True)
