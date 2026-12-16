from fastapi import FastAPI
from app.alert_router import router as alert_router
from app.auth_router import router as auth_router
from app.inventory_router import router as inventory_router
from app.product_router import router as product_router
from app.sales_router import router as sales_router

app = FastAPI(title="KhoAI API")
app.include_router(auth_router)
app.include_router(alert_router)
app.include_router(inventory_router)
app.include_router(product_router)
app.include_router(sales_router)
@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
