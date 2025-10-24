# test_config.py
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

print("=" * 60)
print("配置测试")
print("=" * 60)

try:
    from app.configs import app_config

    print("\n✓ 配置加载成功\n")
    print("数据库配置:")
    print(f"  用户: {app_config.DB_USER}")
    print(f"  主机: {app_config.DB_HOST}:{app_config.DB_PORT}")
    print(f"  数据库: {app_config.DB_DATABASE}")
    print(f"\n同步 URL:")
    print(f"  {app_config.sqlalchemy_database_uri}")
    print(f"\n异步 URL:")
    print(f"  {app_config.sqlalchemy_database_uri_async}")

    # 测试连接
    from sqlalchemy import create_engine, text

    print("\n" + "=" * 60)
    print("测试数据库连接")
    print("=" * 60)

    engine = create_engine(app_config.sqlalchemy_database_uri, echo=False)

    with engine.connect() as conn:
        result = conn.execute(text("SELECT version()"))
        version = result.scalar()
        print(f"\n✓ 连接成功!")
        print(f"  PostgreSQL: {version[:60]}...")

    print("\n" + "=" * 60)
    print("✓ 所有测试通过!")
    print("=" * 60)

except Exception as e:
    print(f"\n✗ 错误: {e}")
    import traceback

    traceback.print_exc()
    sys.exit(1)
