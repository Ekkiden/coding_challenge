import configparser
import logging
import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from routers import production_plan_simulator_router, manage_router


config = configparser.ConfigParser(os.environ)
config.read("application.ini")
logger = logging.getLogger(__name__)


logging.basicConfig(
    level=getattr(logging, config["app"]["log_level"]),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

handler = logging.StreamHandler(sys.stdout)
logging.basicConfig(handlers=[handler], level=config["app"]["log_level"], format='%(asctime)s - %(levelname)s - %(message)s')

app = FastAPI(
    title=config["app"]["app_name"],
    version=config["app"]["version"],
    description="API for calculating power plant production plans",
    debug=config["app"].getboolean("debug"),
    port =int(config["app"]["port"]),
)

app.include_router(production_plan_simulator_router.router)
app.include_router(manage_router.router)


