from flask import redirect, session, url_for, request, render_template, jsonify

from vars import *
from web_functions.other import get_now, get_balance_info


@app.route('/admin')
def admin():
    if 'admin_logged_in' in session:
        return redirect(url_for('cards_requests'))
    return redirect(url_for('admin_login'))


@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == ADMIN_LOGIN and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('cards_requests'))
        else:
            return "Invalid credentials, try again."

    return render_template('admin/admin_login.html')


@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))


@app.route('/admin_panel/cards_requests')
def cards_requests():
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))

    cards_requests_header = ["user_id", "card_id", "paid_amount", "time", "action"]
    cards = db.get("Requests", type="new_card")
    cards_requests_data = [
        [i[1], i[2], f"{float(get_balance_info(db.get("DigitalCards", card_id=i[2])[0][6])[1]) + float(get_settings("CARD_COST_USDT"))} USDT", i[4]] for i in
        cards]
    return render_template('admin/cards_requests.html',
                           cards_requests_header=cards_requests_header,
                           cards_requests=cards_requests_data)


@app.route('/admin_panel/update_balance_requests')
def update_balance_requests():
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))

    upd_balance_requests_header = ["user_id", "card_id", "current_balance", "time", "action"]
    upd_balance = db.get("Requests", type="upd_balance")

    upd_balance_requests = [[i[1], i[2], f"{float(get_balance_info(db.get("DigitalCards", card_id=i[2])[0][6])[1])} USDT", i[4]] for i in
                            upd_balance]

    return render_template('admin/update_balance_requests.html',
                           upd_balance_requests_header=upd_balance_requests_header,
                           upd_balance_requests=upd_balance_requests)


@app.route('/admin_panel/users/<user_id>')
def users(user_id):
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))

    users_header = ["chat_id", "phone number", "email", "full name", "address", "account_status"]

    if user_id == "*":
        users_data = db.get("Users")
    else:
        users_data = db.get("Users", chat_id=user_id)

    return render_template('admin/users.html',
                           users_header=users_header,
                           users=users_data)


@app.route('/admin_panel/transactions/<order_id>')
def transactions(order_id):
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))

    transactions_header = ["order_id", "uuid", "user_id", "card_id", "amount", "status", "created_at"]

    if order_id == "*":
        transactions_data = db.get("Invoices")
    else:
        transactions_data = db.get("Invoices", order_id=order_id)

    return render_template('admin/transactions.html',
                           transactions_header=transactions_header,
                           transactions=transactions_data)


@app.route('/admin_panel/settings')
def settings():
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))

    return render_template('admin/settings_page.html',
                           settings=get_settings())


@app.route('/change_settings', methods=['POST'])
def change_settings():
    data = get_settings()

    data["ADMIN_LOGIN"] = request.form["ADMIN_LOGIN"]
    data["ADMIN_PASSWORD"] = request.form["ADMIN_PASSWORD"]
    data["CARD_COST_USDT"] = int(request.form["CARD_COST_USDT"])
    data["MINIMUM_PAYMENT_AMOUNT_USDT"] = int(request.form["MINIMUM_PAYMENT_AMOUNT_USDT"])
    data["TRANSACTION_FEE_PERCENT"] = int(request.form["TRANSACTION_FEE_PERCENT"])

    with open("settings.json", 'w') as file:
        json.dump(data, file, indent=4)

    return jsonify({"status": "ok"}), 200


@app.route('/delete_user', methods=['POST'])
def delete_user():
    chat_id = request.form['chat_id']
    db.remove("Users", chat_id=chat_id)
    return jsonify({"status": "success"}), 200


@app.route('/accept_new_card', methods=['POST'])
def accept_new_card():
    chat_id = request.form['chat_id']
    card_id = request.form['card_id']
    card_number = request.form['card_number']
    expire_date = request.form['expire_date']
    CVV = request.form['CVV']

    db.update("DigitalCards", updates={
        "card_status": "active",
        "card_number": card_number,
        "expire_date": expire_date,
        "CVV": CVV
    }, card_id=card_id)

    db.remove("Requests", user_id=chat_id, card_id=card_id, type="new_card")
    db.add("Notifications", for_user_id=chat_id, notification=f"Your new card#{card_id} was accepted",
           seen='false', time=get_now())

    return jsonify({"status": "success"}), 200


@app.route('/decline_new_card', methods=['POST'])
def decline_new_card():
    chat_id = request.form['chat_id']
    card_id = request.form['card_id']

    db.remove("DigitalCards", owned_by_id=chat_id, card_id=card_id)
    db.remove("Requests", user_id=chat_id, card_id=card_id, type="new_card")
    db.add("Notifications", for_user_id=chat_id, notification=f"Your request for new card#{card_id} was canceled!",
           seen='false',
           time=get_now())

    return jsonify({"status": "success"}), 200


@app.route('/accept_update_balance', methods=['POST'])
def accept_update_balance():
    chat_id = request.form['chat_id']
    card_id = request.form['card_id']
    new_balance = float(request.form['new_balance'])

    db.update("DigitalCards", updates={"balance": f"{get_now()} | {new_balance}"}, card_id=card_id)

    db.remove("Requests", user_id=chat_id, card_id=card_id, type="upd_balance")
    db.add("Notifications", for_user_id=chat_id, notification=f"Your balance of card#{card_id} was updated!",
           seen='false',
           time=get_now())

    return jsonify({"status": "success"}), 200


@app.route('/remove_upd_balance', methods=['POST'])
def remove_upd_balance():
    chat_id = request.form['chat_id']
    card_id = request.form['card_id']

    db.remove("Requests", user_id=chat_id, card_id=card_id, type="upd_balance")
    db.add("Notifications", for_user_id=chat_id, notification=f"Your balance updating for card#{card_id} was declined!",
           seen='false',
           time=get_now())

    return jsonify({"status": "success"}), 200
