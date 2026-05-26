from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import auth, rules, validation, health

app = FastAPI(
    title="企业费用标准规则引擎系统",
    description="企业费用标准规则引擎系统 - MVP 版本，只为报销系统提供费用合规校验服务",
    version="1.0.0",
    contact={
        "name": "开发团队",
        "description": "企业费用规则引擎"
    }
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(rules.router, prefix="/api/v1")
app.include_router(validation.router, prefix="/api/v1")
app.include_router(health.router, prefix="/api")


@app.get("/")
def root():
    return {
        "service": "企业费用标准规则引擎系统",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }
