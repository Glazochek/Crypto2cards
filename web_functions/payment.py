import pprint
import random

from flask import session, jsonify, request, render_template, redirect, url_for

from vars import *
from web_functions.cryptomus_api import convert_crypto, create_payment, payment_info
from web_functions.other import get_now, format_date, generate_transaction_id, get_balance_info


@app.route('/request_payment', methods=['POST'])
def request_payment():
    usdt_amount = float(request.form['amount'])
    crypto = request.form['crypto']
    network = request.form['network']

    amount_to_pay = usdt_amount
    amount_to_pay *= (1 + get_settings("TRANSACTION_FEE_PERCENT") / 100)

    result = create_payment(
        order_id=generate_transaction_id(),
        amount=amount_to_pay,
        currency="USD",
        to_currency=crypto,
        network=network,
        discount_percent=-2
    )

    # pprint.pprint(result)

    if result:
        db.add("Invoices", order_id=result["order_id"], uuid=result["uuid"], user_id=session["chat_id"],
               amount=usdt_amount, status="pending", expired_at=result["expired_at"], created_at=get_now())

        session["address"] = result["address"]
        session["qr_code"] = result["address_qr_code"]

        return jsonify({"status": "ok", "order_id": result["order_id"]}), 200
    else:
        return jsonify({"status": "failed"}), 200


@app.route('/payment/<order_id>')
def payment(order_id):
    invoice_data = db.get("Invoices", order_id=order_id)[0]
    results = payment_info(invoice_data[1])

    context = {
        "order_id": order_id,
        "uuid": invoice_data[1],
        "card_id": invoice_data[3],
        "network": results["network"].upper(),
        "usdt_amount": invoice_data[4],
        "amount": results["payer_amount"],
        "crypto": results["payer_currency"].upper(),
        "status": invoice_data[5],
        "expired_at": results["expired_at"],
        "created_at": invoice_data[7],
        "address": results["address"],
        "qr_code": results["address_qr_code"],
    }

    FEES = [("crypto2cards fee", str(get_settings("TRANSACTION_FEE_PERCENT")) + "%"), ("cryptomus fee", "2%")]
    if "card_data" not in session.keys():
        FEES = [("new card", str(get_settings("CARD_COST_USDT"))+" USDT"), *FEES]

    return render_template("payment.html", context=context, fees=FEES)


@app.route('/top_up_card', methods=['POST'])
def top_up_card():
    order_id = request.form['order_id']
    uuid = request.form['uuid']
    amount = request.form['amount']

    result = payment_info(uuid)

    payment_status = result["payment_status"]
    # in ["paid", "paid_over"]
    if payment_status:
        if "card_data" in session.keys():
            card_data = session["card_data"]
            card_id = card_data[0]
            balance = f"{get_now()} | {float(get_balance_info(card_data[6])[1]) + float(amount)}"
            db.update("DigitalCards", updates={'balance': balance}, card_id=card_id)
        else:
            balance = f"{get_now()} | {float(amount) - float(get_settings("CARD_COST_USDT"))}"
            card_id = db.add("DigitalCards", owned_by_id=session["chat_id"], card_status="pending",
                             balance=balance, colour=random.choice(ALLOWED_COLORS))
            db.add("Requests", user_id=session["chat_id"], card_id=card_id, type="new_card", time=get_now())
            db.add("History", by_chat_id=session["chat_id"], action_card_id=card_id,
                   action=f"New card#{card_id} was requested",
                   time=get_now())

        db.update("Invoices", updates={"card_id": card_id, "status": "done"}, order_id=order_id)
        db.add("History", by_chat_id=session["chat_id"], action_card_id=card_id,
               action=f"top up:{order_id}", time=get_now())

        return jsonify({"status": "done", "order_id": order_id}), 200
    else:
        return jsonify({"status": "failed"}), 200


@app.route('/cancel_payment', methods=['POST'])
def cancel_payment():
    order_id = request.form['order_id']
    db.update("Invoices", updates={"status": "canceled"}, order_id=order_id)
    return jsonify({"status": "ok"}), 200


@app.route('/transaction/<order_id>')
def transaction(order_id):
    chat_id = session["chat_id"]
    hide_btn = False

    if "@" in order_id:
        order_id = order_id.replace("@", "")
        hide_btn = True

    transaction_data = db.get("Invoices", order_id=order_id, user_id=chat_id)
    if transaction_data:
        amount, status, _, transaction_time = transaction_data[0][4:]
        return render_template('transaction.html', order_id=order_id, status=status,
                               amount=amount, payment_time=format_date(transaction_time), hide_btn=hide_btn)
    else:
        return redirect(url_for('home'))
