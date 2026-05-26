from fastapi import FastAPI

from .routes import predict, features, health

app = FastAPI(
    title="acme-ml-features",
    version="0.6.4",
    description="Online feature store + model serving for the Acme Workflow platform",
)

app.include_router(features.router)
app.include_router(predict.router)
app.include_router(health.router)
