import pytest
from datetime import datetime


class TestValidation:
    def test_submit_validation_without_api_key(self, client):
        response = client.post(
            "/api/v1/validation/submit",
            json={
                "expense_type": "accommodation",
                "city": "北京",
                "employee_level": "高级",
                "amount": 500.0
            }
        )
        assert response.status_code == 401

    def test_submit_validation_without_matching_rule(self, client, api_key_header):
        response = client.post(
            "/api/v1/validation/submit",
            json={
                "expense_type": "accommodation",
                "city": "未知城市",
                "employee_level": "未知职级",
                "amount": 500.0
            },
            headers=api_key_header
        )
        assert response.status_code == 201
        data = response.json()
        assert data["result"] == "pass"
        assert "未找到匹配的规则配置" in data["explanation"]

    def test_submit_validation_with_active_rule(self, client, api_key_header, admin_user, db_session):
        from app.models import ExpenseRule, RuleVersion

        rule = ExpenseRule(
            name="测试住宿费规则",
            description="测试用",
            expense_type="accommodation",
            conditions={
                "city": "测试城市",
                "employee_level": "测试职级",
                "expense_type": "accommodation",
                "limit_amount": 800.0
            },
            is_draft=False,
            created_by=admin_user.id
        )
        db_session.add(rule)
        db_session.commit()
        db_session.refresh(rule)

        version = RuleVersion(
            rule_id=rule.id,
            version_number=1,
            name="测试规则 v1",
            description="测试版本",
            expense_type="accommodation",
            conditions={
                "city": "测试城市",
                "employee_level": "测试职级",
                "expense_type": "accommodation",
                "limit_amount": 800.0
            },
            limit_amount=800.0,
            is_active=True,
            published_by=admin_user.id
        )
        db_session.add(version)
        db_session.commit()

        response = client.post(
            "/api/v1/validation/submit",
            json={
                "expense_type": "accommodation",
                "city": "测试城市",
                "employee_level": "测试职级",
                "amount": 700.0
            },
            headers=api_key_header
        )
        assert response.status_code == 201
        data = response.json()
        assert data["result"] == "pass"
        assert data["input_amount"] == 700.0
        assert data["threshold"] == 800.0

    def test_submit_validation_exceeds_limit(self, client, api_key_header, admin_user, db_session):
        from app.models import ExpenseRule, RuleVersion

        rule = ExpenseRule(
            name="超标测试规则",
            description="测试超标",
            expense_type="accommodation",
            conditions={
                "city": "超标城市",
                "employee_level": "超标职级",
                "expense_type": "accommodation",
                "limit_amount": 500.0
            },
            is_draft=False,
            created_by=admin_user.id
        )
        db_session.add(rule)
        db_session.commit()
        db_session.refresh(rule)

        version = RuleVersion(
            rule_id=rule.id,
            version_number=1,
            name="超标测试规则 v1",
            description="超标测试版本",
            expense_type="accommodation",
            conditions={
                "city": "超标城市",
                "employee_level": "超标职级",
                "expense_type": "accommodation",
                "limit_amount": 500.0
            },
            limit_amount=500.0,
            is_active=True,
            published_by=admin_user.id
        )
        db_session.add(version)
        db_session.commit()

        response = client.post(
            "/api/v1/validation/submit",
            json={
                "expense_type": "accommodation",
                "city": "超标城市",
                "employee_level": "超标职级",
                "amount": 800.0
            },
            headers=api_key_header
        )
        assert response.status_code == 201
        data = response.json()
        assert data["result"] == "need_exception_approval"
        assert data["input_amount"] == 800.0
        assert data["threshold"] == 500.0
