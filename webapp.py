from datetime import datetime
from vars import *
from web_functions.admin import *
from web_functions.cards import *
from web_functions.payment import *
from web_functions.other import to_seconds, format_date


@app.route('/')
@limiter.limit("7 per minute")
def home():
    return render_template('home.html', screen_img=f"{random.randint(1, 3)}.jpg")


@app.route('/text/<text_name>')
def text(text_name):
    path = f'texts/{text_name}.html'
    return render_template(path, COMPANY_NAME=COMPANY_NAME)


@app.route('/non_authorized')
def non_authorized():
    return render_template('non-authorized.html')


@app.route('/user_data', methods=['POST'])
def user_data():
    chat_id = request.form['chat_id']
    username = request.form['username']

    session["chat_id"] = chat_id
    session["username"] = username
    current_user = db.get("Users", chat_id=chat_id)

    if not current_user:
        return jsonify({"access": "non-authorized"}), 200
    else:
        session["current_user"] = list(current_user[0])
        cards = db.get("DigitalCards", owned_by_id=chat_id)
        sorted_cards = sorted(cards, key=lambda x: x[2])
        cards_list = list(map(lambda x: [*x[:6], get_balance_info(x[6])[1], *x[7:]], sorted_cards))

        cards_history = sorted(db.get("History", by_chat_id=chat_id), key=lambda x: to_seconds(x[-1]), reverse=True)
        cards_history_rtn = history_format(cards_history[:5])

        for history in cards_history[10:]:
            db.remove("History", id=history[0])

        db_notifications = db.get("Notifications", for_user_id=chat_id)
        notifications = sorted(db_notifications, key=lambda x: to_seconds(x[4]), reverse=True)
        notifications_rtn = [[*x[:4], format_date(x[4])] for x in notifications]
        new_notifications_num = len(list(filter(lambda x: x[3] == 'false', notifications)))

        for notification in notifications:
            time_spent = datetime.strptime(notification[-1], date_format) - datetime.now()
            if notification[3] == 'true' and time_spent.days > 3:
                db.remove("Notifications", id=notification[0])

        redirect_url = None
        for invoice in db.get("Invoices", user_id=chat_id):
            if datetime.now() < datetime.fromtimestamp(invoice[6]) and invoice[5] == "pending":
                redirect_url = "/payment/" + invoice[0]
                break
            elif (((datetime.now() > datetime.fromtimestamp(invoice[6])) and invoice[5] == "pending") or
                  invoice[5] == "canceled"):
                db.remove("Invoices", order_id=invoice[0])

        user_data_dict = {
            "access": "authorized",
            'chat_id': chat_id,
            'full_name': current_user[0][3],
            'cards': cards_list,
            'cards_history': cards_history_rtn,
            'notifications': notifications_rtn,
            'new_num_ntfs': new_notifications_num,
            'redirect_url': redirect_url
        }

        return jsonify(user_data_dict), 200


@app.route('/notifications_viewed', methods=['POST'])
def notifications_viewed():
    db.update('Notifications', updates={'seen': 'true'}, for_user_id=session["chat_id"])
    return jsonify({"status": "ok"}), 200


@app.errorhandler(Exception)
def handle_all_errors(e):
    code = getattr(e, 'code', 500)
    return render_template("error.html")


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8000, debug=True)
