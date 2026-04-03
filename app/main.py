from fastapi import FastAPI

from app.database import Base, engine
from app.routers import user_settings

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Trading Bot Backend", version="1.0.0")

app.include_router(user_settings.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
