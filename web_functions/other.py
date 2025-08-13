import json
import random
import time
from datetime import datetime
import re
import secrets
import string

from vars import *


def format_card_number(number):
    num_str = str(number)
    formatted = re.sub(r'(.{4})', r'\1 ', num_str)
    return formatted.strip()


def format_number_with_spaces(number):
    integer_part, _, decimal_part = str(number).partition('.')
    integer_part = re.sub(r'(?<=\d)(?=(\d{3})+(?!\d))', ' ', integer_part)
    return f'{integer_part},{decimal_part}' if decimal_part else integer_part


def get_balance_info(balance):
    last_update, balance_num = balance.split(' | ')
    return [format_date(last_update), float(balance_num)]


def get_info(info):
    if ":" in info:
        return info.split(":")
    return [info, "-"]


def history_format(cards_history):
    history_list = []
    for h in cards_history:
        card_id, action, action_time = h[2:5]
        if "top up:" in action:
            order_id = action.split(":")[1]
            invoice = db.get("Invoices", order_id=order_id)
            if invoice:
                amount, status = invoice[0][4:6]
                history_list.append(["Top up", order_id, round(amount, 2), status, format_date(action_time)])
        else:
            history_list.append([action, format_date(action_time)])

    return history_list


def to_seconds(date_time_str):
    return datetime.strptime(f"{date_time_str}", date_format).timestamp()


def get_now():
    return datetime.now().strftime(date_format)


def format_date(date_str):
    date = datetime.strptime(date_str, date_format)
    current_date = datetime.now()

    if date.date() == current_date.date():
        diff = current_date - date

        if diff.seconds // 3600 > 0:
            if diff.seconds // 3600 == 1:
                return f"{diff.seconds // 3600} hour ago"
            else:
                return f"{diff.seconds // 3600} hours ago"
        elif diff.seconds // 60 > 0:
            if diff.seconds // 60 == 1:
                return f"{diff.seconds // 60} minute ago"
            else:
                return f"{diff.seconds // 60} minutes ago"
        else:
            return f"Now"

    if date.year == current_date.year:
        return date.strftime("%d.%m")

    return date.strftime("%d.%m.%Y")


def generate_transaction_id():
    timestamp = int(time.time() * 1000)
    base36 = ''
    chars = string.digits + string.ascii_uppercase
    while timestamp > 0:
        timestamp, remainder = divmod(timestamp, 36)
        base36 = chars[remainder] + base36
    base36 = base36.zfill(6)
    return ''.join(random.sample(base36 + ''.join(random.choices(chars, k=8 - len(base36))), 8))
