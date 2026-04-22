from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from prometheus_fastapi_instrumentator import Instrumentator

from app.database import engine, Base
from app.models import user
from app.models import eeg_session
from app.routers import auth, eeg, predict
from app.migrate import run_migrations

Base.metadata.create_all(bind=engine)
run_migrations()

app = FastAPI(
    title="EEG System API",
    description="System rejestracji i analizy badań EEG z Motor Imagery",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Instrumentator().instrument(app).expose(app)

app.include_router(auth.router)
app.include_router(eeg.router)
app.include_router(predict.router)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }
    for path in schema["paths"].values():
        for method in path.values():
            method["security"] = [{"BearerAuth": []}]
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi


@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "service": "eeg-backend"}


@app.get("/", tags=["System"])
def root():
    return {"message": "EEG System API działa!"}
