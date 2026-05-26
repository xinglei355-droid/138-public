from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.auth import get_current_active_user
from app.database import get_db
from app.models import User, ExpenseRule, RuleVersion
from app.schemas import (
    RuleDraftCreate,
    RuleDraftUpdate,
    RuleDraftResponse,
    RuleVersionResponse
)

router = APIRouter(prefix="/rules", tags=["规则管理"])


@router.post("/drafts", response_model=RuleDraftResponse, status_code=status.HTTP_201_CREATED)
def create_rule_draft(
    rule_data: RuleDraftCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    db_rule = ExpenseRule(
        name=rule_data.name,
        description=rule_data.description,
        expense_type=rule_data.expense_type,
        conditions=rule_data.conditions.model_dump(),
        is_draft=True,
        created_by=current_user.id
    )
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    return db_rule


@router.get("/drafts/{draft_id}", response_model=RuleDraftResponse)
def get_rule_draft(
    draft_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    db_rule = db.query(ExpenseRule).filter(ExpenseRule.id == draft_id).first()
    if not db_rule:
        raise HTTPException(status_code=404, detail="草稿不存在")
    return db_rule


@router.put("/drafts/{draft_id}", response_model=RuleDraftResponse)
def update_rule_draft(
    draft_id: int,
    rule_data: RuleDraftUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    db_rule = db.query(ExpenseRule).filter(ExpenseRule.id == draft_id).first()
    if not db_rule:
        raise HTTPException(status_code=404, detail="草稿不存在")
    if not db_rule.is_draft:
        raise HTTPException(status_code=400, detail="只能更新草稿状态的规则")
    
    update_data = rule_data.model_dump(exclude_unset=True)
    
    if "name" in update_data:
        db_rule.name = update_data["name"]
    if "description" in update_data:
        db_rule.description = update_data["description"]
    if "expense_type" in update_data:
        db_rule.expense_type = update_data["expense_type"]
    if "conditions" in update_data and update_data["conditions"]:
        conditions_update = update_data["conditions"].model_dump(exclude_unset=True)
        for key, value in conditions_update.items():
            db_rule.conditions[key] = value
    
    db.commit()
    db.refresh(db_rule)
    return db_rule


@router.post("/{rule_id}/publish", response_model=RuleVersionResponse, status_code=status.HTTP_201_CREATED)
def publish_rule_version(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    db_rule = db.query(ExpenseRule).filter(ExpenseRule.id == rule_id).first()
    if not db_rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    if not db_rule.is_draft:
        raise HTTPException(status_code=400, detail="该规则已发布，只能基于草稿发布新版本")
    
    existing_versions = db.query(RuleVersion).filter(
        RuleVersion.rule_id == rule_id
    ).order_by(RuleVersion.version_number.desc()).first()
    
    version_number = existing_versions.version_number + 1 if existing_versions else 1
    
    conditions = db_rule.conditions
    if "limit_amount" not in conditions:
        raise HTTPException(status_code=400, detail="规则条件缺少 limit_amount 字段")
    
    db_version = RuleVersion(
        rule_id=rule_id,
        version_number=version_number,
        name=db_rule.name,
        description=db_rule.description,
        expense_type=db_rule.expense_type,
        conditions=db_rule.conditions.copy() if isinstance(db_rule.conditions, dict) else db_rule.conditions,
        limit_amount=conditions.get("limit_amount"),
        is_active=False,
        published_by=current_user.id
    )
    
    db.add(db_version)
    db.commit()
    db.refresh(db_version)
    return db_version


@router.post("/versions/{version_id}/create-draft", response_model=RuleDraftResponse)
def create_draft_from_version(
    version_id: int,
    name: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    db_version = db.query(RuleVersion).filter(RuleVersion.id == version_id).first()
    if not db_version:
        raise HTTPException(status_code=404, detail="版本不存在")
    
    rule_id = db_version.rule_id
    
    db_rule = db.query(ExpenseRule).filter(ExpenseRule.id == rule_id).first()
    if not db_rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    
    db_rule.name = name or f"{db_version.name} (修改稿)"
    db_rule.description = db_version.description
    db_rule.expense_type = db_version.expense_type
    db_rule.conditions = db_version.conditions.copy() if isinstance(db_version.conditions, dict) else db_version.conditions
    db_rule.is_draft = True
    
    db.commit()
    db.refresh(db_rule)
    
    print(f"基于版本 {version_id} (v{db_version.version_number}) 恢复草稿: 规则ID {rule_id}, 草稿ID {db_rule.id}")
    return db_rule


@router.get("/versions", response_model=List[RuleVersionResponse])
def list_rule_versions(
    expense_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    query = db.query(RuleVersion)
    
    if expense_type:
        query = query.filter(RuleVersion.expense_type == expense_type)
    if is_active is not None:
        query = query.filter(RuleVersion.is_active == is_active)
    
    return query.order_by(RuleVersion.published_at.desc()).all()


@router.get("/{rule_id}/versions", response_model=List[RuleVersionResponse])
def list_rule_versions_by_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    db_rule = db.query(ExpenseRule).filter(ExpenseRule.id == rule_id).first()
    if not db_rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    
    return db.query(RuleVersion).filter(
        RuleVersion.rule_id == rule_id
    ).order_by(RuleVersion.version_number.desc()).all()


@router.post("/versions/{version_id}/activate", response_model=RuleVersionResponse)
def activate_rule_version(
    version_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    db_version = db.query(RuleVersion).filter(RuleVersion.id == version_id).first()
    if not db_version:
        raise HTTPException(status_code=404, detail="版本不存在")
    
    if db_version.is_active:
        return db_version
    
    try:
        db.query(RuleVersion).filter(
            RuleVersion.expense_type == db_version.expense_type,
            RuleVersion.conditions.op('->>')('city') == db_version.conditions.get('city'),
            RuleVersion.conditions.op('->>')('employee_level') == db_version.conditions.get('employee_level')
        ).update({"is_active": False}, synchronize_session='fetch')
    except:
        db.query(RuleVersion).filter(
            RuleVersion.expense_type == db_version.expense_type
        ).update({"is_active": False}, synchronize_session='fetch')
    
    db_version.is_active = True
    db.commit()
    db.refresh(db_version)
    return db_version


@router.get("/versions/{version_id}", response_model=RuleVersionResponse)
def get_rule_version(
    version_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    db_version = db.query(RuleVersion).filter(RuleVersion.id == version_id).first()
    if not db_version:
        raise HTTPException(status_code=404, detail="版本不存在")
    return db_version
