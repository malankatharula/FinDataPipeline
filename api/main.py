from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from routers import stocks

app = FastAPI(
    title="FinDataPipeline API",
    description="Financial market data served from an automated ETL pipeline",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/")
def dashboard():
    return FileResponse("/dashboard/index.html")

app.include_router(stocks.router, prefix="/stocks", tags=["Stocks"])

app.mount("/css", StaticFiles(directory="/dashboard/css"), name="css")
app.mount("/js", StaticFiles(directory="/dashboard/js"), name="js")