from backend.config import settings
from backend.database import init_db, SessionLocal
from backend.crud import create_api_key


def main():
    init_db()
    owner = input("请输入 API Key 所属人（可选）：").strip() or None
    quota_input = input(f"请输入配额数量（默认 {settings.default_quota}）：").strip()
    quota = int(quota_input) if quota_input.isdigit() else None

    with SessionLocal() as db:
        key = create_api_key(db, owner=owner, quota=quota, default_quota=settings.default_quota)
        print("生成成功：")
        print(f"API Key: {key.key}")
        print(f"Owner: {key.owner}")
        print(f"Quota: {key.quota}")


if __name__ == "__main__":
    main()
