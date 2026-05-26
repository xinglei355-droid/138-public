import uuid
from datetime import datetime
from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.auth import verify_api_key, get_current_active_user
from app.database import get_db
from app.models import (
    User, ValidationRequest, ValidationResult, RuleVersion
)
from app.schemas import (
    ValidationRequestCreate,
    ValidationResponse,
    ValidationHistoryItem
)

router = APIRouter(prefix="/validation", tags=["费用校验"])


def find_matching_rule(
    db: Session,
    expense_type: str,
    city: Optional[str],
    employee_level: Optional[str]
) -> Optional[RuleVersion]:
    active_rules = db.query(RuleVersion).filter(
        RuleVersion.is_active == True,
        RuleVersion.expense_type == expense_type
    ).all()
    
    matching_rules = []
    
    for rule in active_rules:
        conditions = rule.conditions
        match_score = 0
        
        rule_city = conditions.get('city')
        rule_employee_level = conditions.get('employee_level')
        
        city_match = False
        level_match = False
        
        if rule_city is None or rule_city == city:
            city_match = True
            if rule_city == city:
                match_score += 2
            elif rule_city is None:
                match_score += 1
        
        if rule_employee_level is None or rule_employee_level == employee_level:
            level_match = True
            if rule_employee_level == employee_level:
                match_score += 2
            elif rule_employee_level is None:
                match_score += 1
        
        if city_match and level_match:
            matching_rules.append((rule, match_score))
    
    if matching_rules:
        matching_rules.sort(key=lambda x: x[1], reverse=True)
        return matching_rules[0][0]
    
    return None


@router.post("/submit", response_model=ValidationResponse, status_code=status.HTTP_201_CREATED)
def submit_validation(
    validation_data: ValidationRequestCreate,
    api_key_valid: bool = Depends(verify_api_key),
    db: Session = Depends(get_db)
) -> Any:
    request_id = str(uuid.uuid4())
    
    db_request = ValidationRequest(
        request_id=request_id,
        expense_type=validation_data.expense_type,
        city=validation_data.city,
        employee_level=validation_data.employee_level,
        amount=validation_data.amount
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    
    matching_rule = find_matching_rule(
        db,
        validation_data.expense_type,
        validation_data.city,
        validation_data.employee_level
    )
    
    if not matching_rule:
        result = "pass"
        explanation = f"未找到匹配的规则配置，费用自动通过。费用类型：{validation_data.expense_type}，金额：{validation_data.amount}"
        
        db_result = ValidationResult(
            validation_request_id=db_request.id,
            rule_version_id=None,
            input_amount=validation_data.amount,
            threshold=None,
            result=result,
            explanation=explanation
        )
        db.add(db_result)
        db.commit()
        db.refresh(db_result)
        
        return ValidationResponse(
            request_id=request_id,
            result=result,
            explanation=explanation,
            rule_version_id=None,
            threshold=None,
            input_amount=validation_data.amount
        )
    
    threshold = matching_rule.limit_amount
    input_amount = validation_data.amount
    
    if input_amount <= threshold:
        result = "pass"
        explanation = (
            f"费用校验通过。规则版本：{matching_rule.version_number}，"
            f"阈值：{threshold}，输入金额：{input_amount}。"
            f"城市：{matching_rule.conditions.get('city') or '通用'}，"
            f"职级：{matching_rule.conditions.get('employee_level') or '通用'}。"
        )
    else:
        result = "need_exception_approval"
        explanation = (
            f"费用超标，需特殊审批。规则版本：{matching_rule.version_number}，"
            f"阈值：{threshold}，输入金额：{input_amount}，超出：{input_amount - threshold}。"
            f"城市：{matching_rule.conditions.get('city') or '通用'}，"
            f"职级：{matching_rule.conditions.get('employee_level') or '通用'}。"
        )
    
    db_result = ValidationResult(
        validation_request_id=db_request.id,
        rule_version_id=matching_rule.id,
        input_amount=input_amount,
        threshold=threshold,
        result=result,
        explanation=explanation
    )
    db.add(db_result)
    db.commit()
    db.refresh(db_result)
    
    return ValidationResponse(
        request_id=request_id,
        result=result,
        explanation=explanation,
        rule_version_id=matching_rule.id,
        threshold=threshold,
        input_amount=input_amount
    )


@router.get("/result/{request_id}", response_model=ValidationResponse)
def get_validation_result(
    request_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    db_request = db.query(ValidationRequest).filter(
        ValidationRequest.request_id == request_id
    ).first()
    
    if not db_request:
        raise HTTPException(status_code=404, detail="校验请求不存在")
    
    db_result = db.query(ValidationResult).filter(
        ValidationResult.validation_request_id == db_request.id
    ).first()
    
    if not db_result:
        raise HTTPException(status_code=404, detail="校验结果不存在")
    
    return ValidationResponse(
        request_id=request_id,
        result=db_result.result,
        explanation=db_result.explanation,
        rule_version_id=db_result.rule_version_id if db_result.rule_version_id != 0 else None,
        threshold=db_result.threshold if db_result.threshold != 0 else None,
        input_amount=db_result.input_amount
    )


@router.get("/history", response_model=List[ValidationHistoryItem])
def get_validation_history(
    expense_type: Optional[str] = None,
    result: Optional[str] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    query = db.query(ValidationRequest).order_by(
        desc(ValidationRequest.requested_at)
    )
    
    if expense_type:
        query = query.filter(ValidationRequest.expense_type == expense_type)
    
    requests = query.limit(limit).all()
    
    history_items = []
    for req in requests:
        db_result = db.query(ValidationResult).filter(
            ValidationResult.validation_request_id == req.id
        ).first()
        
        history_items.append(ValidationHistoryItem(
            id=req.id,
            request_id=req.request_id,
            expense_type=req.expense_type,
            city=req.city,
            employee_level=req.employee_level,
            amount=req.amount,
            requested_at=req.requested_at,
            result=db_result.result if db_result else None,
            explanation=db_result.explanation if db_result else None
        ))
    
    return history_items
