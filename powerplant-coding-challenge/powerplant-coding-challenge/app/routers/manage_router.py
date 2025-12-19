import configparser
import os
from fastapi import APIRouter



config = configparser.ConfigParser(os.environ)
config.read("application.ini")

router = APIRouter(tags=["manage"])


@router.get("/")
async def root():
    return {
        "name": config["app"]["app_name"],
        "version": config["app"]["version"],
        "status": "running",
    }


@router.get("/health")
async def health():
    return {"status": "UP"}

