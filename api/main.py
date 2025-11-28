"""FastAPI 主应用"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.routers import solver, health, save_image
from utils.logger import default_logger

# 创建 FastAPI 应用
app = FastAPI(
    title="数学问题解答 API",
    description="基于 ThinkThinkSyn 的数学问题解答服务",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(health.router)
app.include_router(solver.router, prefix="/api")
app.include_router(save_image.router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    default_logger.info("FastAPI 应用启动")
    default_logger.info("API 文档地址: http://localhost:8000/docs")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时的清理"""
    default_logger.info("FastAPI 应用关闭")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理"""
    default_logger.error(f"未处理的异常: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "内部服务器错误",
            "detail": str(exc)
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

