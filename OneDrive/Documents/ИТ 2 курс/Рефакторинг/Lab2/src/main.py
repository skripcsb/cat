from fastapi import FastAPI
from src.routers.task import router as task_router
from src.db import engine, Base

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(task_router)