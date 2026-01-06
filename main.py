from fastapi import FastAPI
from routers import auth, expenses, categories, accounts, budgets, incomes, recurring, transfer, logs, dashboard


# app'i başlatıyoruz
app = FastAPI(title="Finans API")

# Router'ları (Alt şubeleri) merkeze bağlıyoruz
app.include_router(auth.router)
app.include_router(expenses.router)
app.include_router(categories.router)
app.include_router(accounts.router)
app.include_router(budgets.router)
app.include_router(incomes.router)
app.include_router(recurring.router)
app.include_router(transfer.router)
app.include_router(logs.router)
app.include_router(dashboard.router)


@app.get("/")
async def root():
    return {"message": "Finans API operasyonel! 🚀"}