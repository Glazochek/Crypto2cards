import json
import os
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv
from database.database_functions import Database
from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


load_dotenv()

WEBSITE_URL = os.getenv('WEBSITE_URL')
WEB_APP = os.getenv('WEBAPP_URL')
BOT_TOKEN = os.getenv("BOT_TOKEN")

MERCHANT_UUID = os.getenv("MERCHANT_UUID")
PAYMENT_API_KEY = os.getenv("PAYMENT_API_KEY")
PAYOUT_API_KEY = os.getenv("PAYOUT_API_KEY")
USER_API_KEY = os.getenv("USER_API_KEY")

COMPANY_NAME = "Crypto2cards"

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher(storage=MemoryStorage(), bot=bot)

app = Flask(__name__)

limiter = Limiter(key_func=get_remote_address)
limiter.init_app(app)

app.secret_key = os.getenv("FLASK_APP_KEY")
app.config['UPLOAD_FOLDER'] = 'uploads'

db = Database()
date_format = "%d.%m.%Y %H:%M:%S.%f"


def get_settings(key=None):
    with open('settings.json', 'r') as file:
        rtn = json.load(file)
        if key:
            return rtn[key]
        return rtn


ADMIN_LIST = get_settings("ADMIN_LIST")
ALLOWED_CRYPTO = get_settings("ALLOWED_CRYPTO")
ALLOWED_COLORS = get_settings("ALLOWED_COLORS")

ADMIN_LOGIN = os.getenv("ADMIN_LOGIN")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

DB_LOGIN = os.getenv("DB_LOGIN")
DB_PASSWORD = os.getenv("DB_PASSWORD")

