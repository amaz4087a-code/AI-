"""删除 weather_data 表中重复的 (city, date) 记录，并添加唯一约束"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pymysql
from config.settings import settings


def main():
    conn = pymysql.connect(
        host=settings.MYSQL_HOST,
        port=settings.MYSQL_PORT,
        user=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
        database=settings.MYSQL_DB,
        charset=settings.MYSQL_CHARSET,
    )
    cursor = conn.cursor()

    # 1. 删除重复记录，保留每个 (city, date) 的 id 最小一条
    print("正在删除重复记录...")
    sql = """
        DELETE t1 FROM weather_data t1
        INNER JOIN weather_data t2
        WHERE t1.id > t2.id
          AND t1.city = t2.city
          AND t1.date = t2.date
    """
    cursor.execute(sql)
    deleted = cursor.rowcount
    conn.commit()
    print(f"已删除 {deleted} 条重复记录")

    # 2. 添加唯一约束
    print("正在添加唯一索引...")
    try:
        cursor.execute("ALTER TABLE weather_data ADD UNIQUE INDEX uq_city_date (city, date)")
        conn.commit()
        print("唯一索引 uq_city_date(city, date) 添加成功")
    except pymysql.err.OperationalError as e:
        if e.args[0] == 1061:  # Duplicate key name
            print("唯一索引已存在，跳过")
        else:
            raise

    cursor.close()
    conn.close()
    print("去重完成！")


if __name__ == "__main__":
    main()
