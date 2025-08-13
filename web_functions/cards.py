from flask import session, render_template, jsonify

from vars import *
from web_functions.other import format_number_with_spaces, get_now, history_format, format_date, format_card_number, \
    get_balance_info


@app.route('/card/<card_id>')
def card(card_id):
    bd_card = db.get("DigitalCards", card_id=card_id)[0]
    history = db.get("History", by_chat_id=session["chat_id"], action_card_id=card_id)[::-1][:5]

    card_data = {
        "card_id": bd_card[0],
        "card_status": bd_card[2],
        "card_number": format_card_number(bd_card[3]),
        "expire_date": bd_card[4],
        "CVV": bd_card[5],
        "balance": get_balance_info(bd_card[6]),
        "colour": bd_card[7],
        "background_colour": bd_card[7],
        "history": history_format(history)
    }
    session["card_data"] = bd_card
    return render_template('card.html', card_data=card_data, COMPANY_NAME=COMPANY_NAME)


@app.route('/request_update_balance/<card_id>', methods=['POST'])
def request_update_balance(card_id):
    last_update = db.get("Requests", user_id=session["chat_id"], card_id=card_id, type="upd_balance")
    if not last_update:
        db.add("Requests", user_id=session["chat_id"], card_id=card_id, type="upd_balance", time=get_now())
        db.add("History", by_chat_id=session["chat_id"], action_card_id=card_id, action="Update balance request",
               time=get_now())
        return jsonify({"status": "success"}), 200
    return jsonify({"status": "already_done"}), 200


@app.route('/top_up_page/<create_new_card>')
def top_up_page(create_new_card):
    if create_new_card == "true":
        add_card = True
        if "card_data" in session.keys():
            del session["card_data"]
    else:
        add_card = False
    return render_template('top_up.html', add_card=add_card,
                           card_cost=get_settings("CARD_COST_USDT"),
                           min_top_up=get_settings("MINIMUM_PAYMENT_AMOUNT_USDT"),
                           crypto_list=get_settings("ALLOWED_CRYPTO"))


@app.route('/delete_card/<card_id>', methods=['POST'])
def delete_card(card_id):
    db.remove("DigitalCards", card_id=card_id)
    db.remove("Requests", card_id=card_id)
    return jsonify({"status": "success"}), 200
