import asyncio
from datetime import datetime
from sqlalchemy.orm import Session

from app.database import engine, SessionLocal
from app.models import User, ExpenseRule, RuleVersion
from app.auth import get_password_hash


def create_admin_user(db: Session):
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        admin = User(
            username="admin",
            email="admin@example.com",
            full_name="财务管理员",
            hashed_password=get_password_hash("admin123"),
            is_admin=True,
            is_active=True
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        print("创建管理员用户: admin / admin123")
    else:
        print("管理员用户已存在")
    return admin


def create_sample_rules(db: Session, admin: User):
    existing_versions = db.query(RuleVersion).count()
    if existing_versions > 0:
        print("样例规则已存在，跳过创建")
        return

    accommodation_rule = ExpenseRule(
        name="北京高级员工住宿费标准",
        description="北京地区高级员工住宿费用上限标准",
        expense_type="accommodation",
        conditions={
            "city": "北京",
            "employee_level": "高级",
            "expense_type": "accommodation",
            "limit_amount": 800.0
        },
        is_draft=False,
        created_by=admin.id
    )
    db.add(accommodation_rule)
    db.commit()
    db.refresh(accommodation_rule)

    accommodation_v1 = RuleVersion(
        rule_id=accommodation_rule.id,
        version_number=1,
        name="北京高级员工住宿费标准 v1",
        description="初始版本：北京地区高级员工住宿上限800元/晚",
        expense_type="accommodation",
        conditions={
            "city": "北京",
            "employee_level": "高级",
            "expense_type": "accommodation",
            "limit_amount": 800.0
        },
        limit_amount=800.0,
        is_active=True,
        published_by=admin.id
    )
    db.add(accommodation_v1)

    accommodation_general_rule = ExpenseRule(
        name="北京普通员工住宿费标准",
        description="北京地区普通员工住宿费用上限标准",
        expense_type="accommodation",
        conditions={
            "city": "北京",
            "employee_level": "普通",
            "expense_type": "accommodation",
            "limit_amount": 500.0
        },
        is_draft=False,
        created_by=admin.id
    )
    db.add(accommodation_general_rule)
    db.commit()
    db.refresh(accommodation_general_rule)

    accommodation_general_v1 = RuleVersion(
        rule_id=accommodation_general_rule.id,
        version_number=1,
        name="北京普通员工住宿费标准 v1",
        description="初始版本：北京地区普通员工住宿上限500元/晚",
        expense_type="accommodation",
        conditions={
            "city": "北京",
            "employee_level": "普通",
            "expense_type": "accommodation",
            "limit_amount": 500.0
        },
        limit_amount=500.0,
        is_active=True,
        published_by=admin.id
    )
    db.add(accommodation_general_v1)

    entertainment_rule = ExpenseRule(
        name="上海招待费标准",
        description="上海地区业务招待费用上限标准",
        expense_type="entertainment",
        conditions={
            "city": "上海",
            "employee_level": None,
            "expense_type": "entertainment",
            "limit_amount": 2000.0
        },
        is_draft=False,
        created_by=admin.id
    )
    db.add(entertainment_rule)
    db.commit()
    db.refresh(entertainment_rule)

    entertainment_v1 = RuleVersion(
        rule_id=entertainment_rule.id,
        version_number=1,
        name="上海招待费标准 v1",
        description="初始版本：上海地区招待费上限2000元/次",
        expense_type="entertainment",
        conditions={
            "city": "上海",
            "employee_level": None,
            "expense_type": "entertainment",
            "limit_amount": 2000.0
        },
        limit_amount=2000.0,
        is_active=True,
        published_by=admin.id
    )
    db.add(entertainment_v1)

    general_accommodation_rule = ExpenseRule(
        name="通用住宿费标准",
        description="其他城市通用住宿费用上限标准",
        expense_type="accommodation",
        conditions={
            "city": None,
            "employee_level": None,
            "expense_type": "accommodation",
            "limit_amount": 400.0
        },
        is_draft=False,
        created_by=admin.id
    )
    db.add(general_accommodation_rule)
    db.commit()
    db.refresh(general_accommodation_rule)

    general_accommodation_v1 = RuleVersion(
        rule_id=general_accommodation_rule.id,
        version_number=1,
        name="通用住宿费标准 v1",
        description="初始版本：其他城市住宿上限400元/晚",
        expense_type="accommodation",
        conditions={
            "city": None,
            "employee_level": None,
            "expense_type": "accommodation",
            "limit_amount": 400.0
        },
        limit_amount=400.0,
        is_active=False,
        published_by=admin.id
    )
    db.add(general_accommodation_v1)

    db.commit()
    print("创建样例规则完成")
    print("  - 北京高级员工住宿费：800元/晚 (已启用)")
    print("  - 北京普通员工住宿费：500元/晚 (已启用)")
    print("  - 上海招待费：2000元/次 (已启用)")
    print("  - 通用住宿费：400元/晚 (未启用)")


def main():
    db = SessionLocal()
    try:
        print("开始初始化种子数据...")
        admin = create_admin_user(db)
        create_sample_rules(db, admin)
        print("种子数据初始化完成！")
    finally:
        db.close()


if __name__ == "__main__":
    main()
