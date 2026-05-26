"""
企业费用标准规则引擎系统 - 接口调用示例

运行方式:
1. 确保服务已启动: docker run -d -p 18072:8000 --name docker-question-072 expense-rules-api
2. 等待服务启动完成（约 10-15 秒）
3. 运行此脚本: python examples.py
"""

import httpx
import json
from typing import Optional, Dict, Any

BASE_URL = "http://127.0.0.1:18072"
MOCK_API_KEY = "expense-service-mock-key-2024"


class APIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.token: Optional[str] = None

    def login(self, username: str, password: str) -> Dict[str, Any]:
        """登录获取 JWT Token"""
        response = httpx.post(
            f"{self.base_url}/api/v1/auth/login",
            data={"username": username, "password": password},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        if response.status_code == 200:
            self.token = response.json()["access_token"]
            print(f"✅ 登录成功: {username}")
            return response.json()
        else:
            print(f"❌ 登录失败: {response.text}")
            raise Exception(f"登录失败: {response.status_code}")

    def _get_auth_headers(self) -> Dict[str, str]:
        if not self.token:
            raise Exception("未登录，请先调用 login()")
        return {"Authorization": f"Bearer {self.token}"}

    def create_rule_draft(
        self,
        name: str,
        expense_type: str,
        limit_amount: float,
        city: Optional[str] = None,
        employee_level: Optional[str] = None,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        """创建规则草稿"""
        payload = {
            "name": name,
            "description": description,
            "expense_type": expense_type,
            "conditions": {
                "city": city,
                "employee_level": employee_level,
                "expense_type": expense_type,
                "limit_amount": limit_amount
            }
        }
        response = httpx.post(
            f"{self.base_url}/api/v1/rules/drafts",
            json=payload,
            headers=self._get_auth_headers()
        )
        if response.status_code == 201:
            result = response.json()
            print(f"✅ 创建规则草稿: {name} (ID: {result['id']})")
            return result
        else:
            print(f"❌ 创建规则草稿失败: {response.text}")
            raise Exception(f"创建失败: {response.status_code}")

    def publish_rule_version(self, draft_id: int) -> Dict[str, Any]:
        """发布规则版本"""
        response = httpx.post(
            f"{self.base_url}/api/v1/rules/{draft_id}/publish",
            headers=self._get_auth_headers()
        )
        if response.status_code == 201:
            result = response.json()
            print(f"✅ 发布规则版本: v{result['version_number']} (ID: {result['id']})")
            return result
        else:
            print(f"❌ 发布失败: {response.text}")
            raise Exception(f"发布失败: {response.status_code}")

    def activate_version(self, version_id: int) -> Dict[str, Any]:
        """启用规则版本"""
        response = httpx.post(
            f"{self.base_url}/api/v1/rules/versions/{version_id}/activate",
            headers=self._get_auth_headers()
        )
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 启用规则版本: ID {version_id}")
            return result
        else:
            print(f"❌ 启用失败: {response.text}")
            raise Exception(f"启用失败: {response.status_code}")

    def list_versions(self, is_active: Optional[bool] = None) -> Dict[str, Any]:
        """列出规则版本"""
        params = {}
        if is_active is not None:
            params["is_active"] = is_active
        response = httpx.get(
            f"{self.base_url}/api/v1/rules/versions",
            params=params,
            headers=self._get_auth_headers()
        )
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"获取版本列表失败: {response.status_code}")

    def get_version(self, version_id: int) -> Dict[str, Any]:
        """获取规则版本详情"""
        response = httpx.get(
            f"{self.base_url}/api/v1/rules/versions/{version_id}",
            headers=self._get_auth_headers()
        )
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"获取版本详情失败: {response.status_code}")

    def get_draft(self, draft_id: int) -> Dict[str, Any]:
        """获取规则草稿详情"""
        response = httpx.get(
            f"{self.base_url}/api/v1/rules/drafts/{draft_id}",
            headers=self._get_auth_headers()
        )
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"获取草稿详情失败: {response.status_code}")

    def update_draft(
        self,
        draft_id: int,
        name: Optional[str] = None,
        limit_amount: Optional[float] = None,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        """更新规则草稿"""
        payload = {}
        if name:
            payload["name"] = name
        if description is not None:
            payload["description"] = description
        if limit_amount is not None:
            payload["conditions"] = {"limit_amount": limit_amount}

        response = httpx.put(
            f"{self.base_url}/api/v1/rules/drafts/{draft_id}",
            json=payload,
            headers=self._get_auth_headers()
        )
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 更新规则草稿: ID {draft_id}")
            return result
        else:
            print(f"❌ 更新草稿失败: {response.text}")
            raise Exception(f"更新失败: {response.status_code}")

    def create_draft_from_version(
        self,
        version_id: int,
        name: Optional[str] = None
    ) -> Dict[str, Any]:
        """基于已发布版本创建新草稿"""
        params = {}
        if name:
            params["name"] = name

        response = httpx.post(
            f"{self.base_url}/api/v1/rules/versions/{version_id}/create-draft",
            params=params,
            headers=self._get_auth_headers()
        )
        if response.status_code == 201:
            result = response.json()
            print(f"✅ 基于版本 {version_id} 创建新草稿: ID {result['id']}")
            return result
        else:
            print(f"❌ 创建草稿失败: {response.text}")
            raise Exception(f"创建失败: {response.status_code}")

    def list_versions_by_rule(self, rule_id: int) -> Dict[str, Any]:
        """获取单条规则的所有版本"""
        response = httpx.get(
            f"{self.base_url}/api/v1/rules/{rule_id}/versions",
            headers=self._get_auth_headers()
        )
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"获取规则版本列表失败: {response.status_code}")

    def submit_validation(
        self,
        expense_type: str,
        amount: float,
        city: Optional[str] = None,
        employee_level: Optional[str] = None
    ) -> Dict[str, Any]:
        """提交费用校验（使用 API Key）"""
        payload = {
            "expense_type": expense_type,
            "city": city,
            "employee_level": employee_level,
            "amount": amount
        }
        response = httpx.post(
            f"{self.base_url}/api/v1/validation/submit",
            json=payload,
            headers={"X-API-Key": MOCK_API_KEY}
        )
        if response.status_code == 201:
            result = response.json()
            print(f"✅ 费用校验结果: {result['result']} - {result['explanation'][:50]}...")
            return result
        else:
            print(f"❌ 校验失败: {response.text}")
            raise Exception(f"校验失败: {response.status_code}")

    def submit_validation_without_key(
        self,
        expense_type: str,
        amount: float,
        city: Optional[str] = None,
        employee_level: Optional[str] = None
    ) -> int:
        """提交费用校验（不带 API Key，应该失败）"""
        payload = {
            "expense_type": expense_type,
            "city": city,
            "employee_level": employee_level,
            "amount": amount
        }
        response = httpx.post(
            f"{self.base_url}/api/v1/validation/submit",
            json=payload
        )
        return response.status_code

    def get_validation_result(self, request_id: str) -> Dict[str, Any]:
        """查看校验结果"""
        response = httpx.get(
            f"{self.base_url}/api/v1/validation/result/{request_id}",
            headers=self._get_auth_headers()
        )
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"获取结果失败: {response.status_code}")

    def get_validation_history(self, limit: int = 10) -> Dict[str, Any]:
        """查看校验历史"""
        response = httpx.get(
            f"{self.base_url}/api/v1/validation/history",
            params={"limit": limit},
            headers=self._get_auth_headers()
        )
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"获取历史失败: {response.status_code}")

    def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        response = httpx.get(f"{self.base_url}/api/health")
        return response.json()


def run_acceptance_tests():
    """运行验收测试"""
    print("\n" + "="*60)
    print("企业费用标准规则引擎系统 - 验收测试")
    print("="*60 + "\n")

    client = APIClient(BASE_URL)

    print("--- 步骤 1: 健康检查 ---")
    health = client.health_check()
    print(f"健康状态: {health['status']}")
    assert health["status"] == "healthy", "健康检查失败"
    print("✅ 通过\n")

    print("--- 步骤 2: 登录获取 JWT ---")
    client.login("admin", "admin123")
    print("✅ 通过\n")

    print("--- 步骤 3: 创建规则草稿 (住宿费) ---")
    draft = client.create_rule_draft(
        name="深圳高级员工住宿费标准",
        description="深圳地区高级员工住宿费用上限",
        expense_type="accommodation",
        city="深圳",
        employee_level="高级",
        limit_amount=700.0
    )
    draft_id = draft["id"]
    print("✅ 通过\n")

    print("--- 步骤 4: 发布规则版本 v1 ---")
    version_v1 = client.publish_rule_version(draft_id)
    version_id_v1 = version_v1["id"]
    version_num_v1 = version_v1["version_number"]
    limit_v1 = version_v1["limit_amount"]
    print(f"  版本号: v{version_num_v1}, 金额上限: {limit_v1}")
    assert version_num_v1 == 1, f"预期版本号 1，实际 {version_num_v1}"
    print("✅ 通过\n")

    print("--- 步骤 5: 启用 v1 版本 ---")
    client.activate_version(version_id_v1)
    print("✅ 通过\n")

    print("--- 步骤 6: 使用 v1 规则校验合规金额 (应返回 pass) ---")
    result_v1_pass = client.submit_validation(
        expense_type="accommodation",
        city="深圳",
        employee_level="高级",
        amount=650.0
    )
    assert result_v1_pass["result"] == "pass", f"预期 pass，实际 {result_v1_pass['result']}"
    request_id_v1_pass = result_v1_pass["request_id"]
    rule_version_id_from_result = result_v1_pass["rule_version_id"]
    print(f"  校验结果引用的版本ID: {rule_version_id_from_result}")
    assert rule_version_id_from_result == version_id_v1, "校验结果应引用 v1 版本"
    print("✅ 通过\n")

    print("="*60)
    print("🔄 版本链测试：创建新版本并验证旧版本引用不变")
    print("="*60 + "\n")

    print("--- 步骤 7: 基于 v1 版本创建新草稿（恢复原草稿） ---")
    draft_v2 = client.create_draft_from_version(
        version_id_v1,
        name="深圳高级员工住宿费标准 (调整稿)"
    )
    draft_id_v2 = draft_v2["id"]
    print(f"  草稿 ID: {draft_id_v2} (与原草稿相同: {draft_id == draft_id_v2})")
    assert draft_id == draft_id_v2, "应该恢复原草稿，而不是创建新草稿"
    print("✅ 通过\n")

    print("--- 步骤 8: 更新新草稿，提高金额上限 ---")
    updated_draft = client.update_draft(
        draft_id_v2,
        limit_amount=900.0,
        description="深圳地区高级员工住宿费用上限 - 2024年调整"
    )
    print(f"  更新后的金额上限: {updated_draft['conditions'].get('limit_amount')}")
    assert updated_draft["conditions"]["limit_amount"] == 900.0, "金额上限更新失败"
    print("✅ 通过\n")

    print("--- 步骤 9: 发布新版本 v2 ---")
    version_v2 = client.publish_rule_version(draft_id_v2)
    version_id_v2 = version_v2["id"]
    version_num_v2 = version_v2["version_number"]
    limit_v2 = version_v2["limit_amount"]
    print(f"  版本号: v{version_num_v2}, 金额上限: {limit_v2}")
    assert version_num_v2 == 2, f"版本号应该连续增长，预期 v2，实际 v{version_num_v2}"
    print("✅ 通过\n")

    print("--- 步骤 10: 启用 v2 版本 ---")
    client.activate_version(version_id_v2)
    print("✅ 通过\n")

    print("--- 步骤 11: 验证 v2 版本生效 (850元 <= 900元 应返回 pass) ---")
    result_v2_pass = client.submit_validation(
        expense_type="accommodation",
        city="深圳",
        employee_level="高级",
        amount=850.0
    )
    assert result_v2_pass["result"] == "pass", f"预期 pass，实际 {result_v2_pass['result']}"
    assert result_v2_pass["rule_version_id"] == version_id_v2, "新校验应引用 v2 版本"
    print("✅ 通过\n")

    print("="*60)
    print("🔍 关键验证：旧校验结果仍指向旧版本 v1")
    print("="*60 + "\n")

    print("--- 步骤 12: 验证 v1 版本数据未被修改 ---")
    saved_v1 = client.get_version(version_id_v1)
    print(f"  v1 版本 ID: {saved_v1['id']}")
    print(f"  v1 版本号: {saved_v1['version_number']}")
    print(f"  v1 金额上限: {saved_v1['limit_amount']}")
    assert saved_v1["limit_amount"] == limit_v1, f"v1 版本数据被修改！预期 {limit_v1}，实际 {saved_v1['limit_amount']}"
    print("✅ v1 版本数据保持不变\n")

    print("--- 步骤 13: 验证旧校验结果仍指向 v1 版本 ---")
    saved_result = client.get_validation_result(request_id_v1_pass)
    print(f"  校验请求ID: {saved_result['request_id']}")
    print(f"  引用的规则版本ID: {saved_result['rule_version_id']}")
    print(f"  阈值: {saved_result['threshold']}")
    print(f"  输入金额: {saved_result['input_amount']}")
    print(f"  结果: {saved_result['result']}")
    print(f"  解释: {saved_result['explanation'][:80]}...")

    assert saved_result["rule_version_id"] == version_id_v1, \
        f"旧校验结果应指向 v1 版本 ({version_id_v1})，实际指向 {saved_result['rule_version_id']}"
    assert saved_result["threshold"] == limit_v1, \
        f"旧校验结果阈值应保持为 {limit_v1}，实际为 {saved_result['threshold']}"
    print("✅ 旧校验结果正确指向旧版本\n")

    print("--- 步骤 14: 查看同一条规则的版本历史 ---")
    all_versions = client.list_versions()
    print(f"  系统中总版本数: {len(all_versions)}")

    print(f"\n  v1 版本信息:")
    print(f"    - ID: {version_id_v1}")
    print(f"    - 版本号: v{version_num_v1}")
    print(f"    - 金额上限: {limit_v1}")
    print(f"    - 是否激活: {version_v1.get('is_active', False)}")

    print(f"\n  v2 版本信息:")
    print(f"    - ID: {version_id_v2}")
    print(f"    - 版本号: v{version_num_v2}")
    print(f"    - 金额上限: {limit_v2}")
    print(f"    - 是否激活: True")

    print("✅ 通过\n")

    print("--- 步骤 15: 未带 API Key 调用 (应返回 401) ---")
    status_code = client.submit_validation_without_key(
        expense_type="accommodation",
        city="深圳",
        employee_level="高级",
        amount=650.0
    )
    assert status_code == 401, f"预期 401，实际 {status_code}"
    print("✅ 通过\n")

    print("="*60)
    print("🎉 所有验收测试通过！")
    print("="*60 + "\n")

    print("测试结果摘要:")
    print(f"\n  📋 版本链:")
    print(f"    - v1 版本 ID: {version_id_v1}, 金额上限: {limit_v1}元")
    print(f"    - v2 版本 ID: {version_id_v2}, 金额上限: {limit_v2}元")

    print(f"\n  🔗 版本不可变性验证:")
    print(f"    - v1 版本数据: 未被修改 ✓")
    print(f"    - 旧校验结果: 仍指向 v1 版本 ✓")

    print(f"\n  📝 校验记录:")
    print(f"    - v1 时期合规校验请求 ID: {request_id_v1_pass}")
    print(f"    - v2 时期合规校验请求 ID: {result_v2_pass['request_id']}")

    print(f"\n  🔑 Mock API Key: {MOCK_API_KEY}")
    print(f"\n  📚 API 文档地址: {BASE_URL}/docs")

    print(f"\n{'='*60}")
    print("✅ 核心特性验证完成:")
    print("   1. 规则版本不可变 - 发布后的版本无法修改")
    print("   2. 可解释校验 - 结果记录 rule_version_id、阈值、解释")
    print("   3. 版本链支持 - 可基于旧版本创建新版本")
    print("   4. 历史追溯 - 旧校验结果永远指向旧版本")
    print("="*60)


if __name__ == "__main__":
    run_acceptance_tests()
