from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config.application import config
from app.http.controllers.api.PredictionController import router as prediction

__version__ = "0.1.0"


def create_app() -> FastAPI:
    """
    Create The Application
    The first thing we will do is create a new application instance
    which serves as the "glue" for all the components of the api.
    :return: FastAPI
    """
    app = FastAPI(
        title=config["name"] or "Web API",
        description="REST API for serve machine learning models",
        version=__version__,
        debug=str(config["debug"]).lower() in ("1", "true"),
    )

    # CORS_DOMAINS is a comma separated list; empty or unset allows any origin.
    origins = [origin.strip() for origin in (config["origins"] or "*").split(",")]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register routes
    app.include_router(prediction)

    return app
