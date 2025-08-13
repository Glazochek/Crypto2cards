
function post_request(path, data) {
    const formData = new FormData();

    for (const key in data) {
        if (data.hasOwnProperty(key)) {
            formData.append(key, data[key]);
        }
    }

    return fetch(path, {
        method: 'POST',
        body: formData
    });
}


function closePopup(block_id) {
    const popup = document.getElementById("popup");
    popup.style.display = "none";
    document.getElementById(block_id).style.display = 'none';
}


function openPopupUpdateBalance(chat_id, card_id) {
    const new_balance = document.getElementById("new_balance")
    new_balance.style.border = "1px grey solid"
    document.getElementById("send_upd_balance").addEventListener(
        "click",  async () => {
            await UpdateBalance(chat_id, card_id);
        });
    document.getElementById("new_balance").value = '';

    document.getElementById('chat_id').textContent = chat_id;
    document.getElementById("popup").style.display = 'flex';
    document.getElementById("upd_balance").style.display = 'flex';
}

function openPopupNewCard(chat_id, card_id) {
    document.getElementById("send_new_card").addEventListener(
        "click",  async () => {
            await SendNewCard(chat_id, card_id);
        });

    const card_number = document.getElementById("cardNumber")
    const expire_date = document.getElementById("expiryDate")
    const CVV = document.getElementById("cvv")

    card_number.style.border = "1px grey solid";
    expire_date.style.border = "1px grey solid";
    CVV.style.border = "1px grey solid";

    card_number.value = '';
    expire_date.value = '';
    CVV.value = '';

    document.getElementById('chat_id').textContent = chat_id;
    document.getElementById("popup").style.display = 'flex';
    document.getElementById("new_card").style.display = 'flex';

}


async function UpdateBalance(chat_id, card_id) {
    let response;
    const new_balance = document.getElementById("new_balance")
    if (/^\d+$/.test(new_balance.value) && 0 <= new_balance.value) {
        new_balance.style.border = "1px grey solid"
        response = await post_request('/accept_update_balance', {
            "chat_id": chat_id,
            "card_id": card_id,
            'new_balance': new_balance.value,
        })

        if (response.ok) {
            closePopup("upd_balance");
            // document.getElementById(`upd_balance_${chat_id}_${card_id}`).style.display = 'none';
            location.reload();
        }
    } else {
        new_balance.style.border = "2px red solid"
    }
}



async function remove_upd_balance(chat_id, card_id) {
    let response;
    const userConfirmed = window.confirm("Are you sure you want to delete?");
    if (userConfirmed) {
        response = await post_request('/remove_upd_balance', {
            "chat_id": chat_id,
            "card_id": card_id
        })

        if (response.ok) {
            // document.getElementById(`upd_balance_${chat_id}_${card_id}`).style.display = 'none';
            location.reload();
        }
    }
}

async function SendNewCard(chat_id, card_id) {
    let response;
    const card_number = document.getElementById("cardNumber")
    const expire_date = document.getElementById("expiryDate")
    const CVV = document.getElementById("cvv")

    card_number.style.border = "1px grey solid";
    expire_date.style.border = "1px grey solid";
    CVV.style.border = "1px grey solid";

    if ((/^\d+$/.test(card_number.value) && card_number.value.length === 16)) {
        if (expire_date.value.includes("/") && (expire_date.value.length <= 5 && expire_date.value.length >= 2)) {
            if (CVV.value.length === 3) {
                response = await post_request('/accept_new_card', {
                    "chat_id": chat_id,
                    "card_id": card_id,
                    'card_number': card_number.value,
                    'expire_date': expire_date.value,
                    'CVV': CVV.value
                })
                if (response.ok) {
                    closePopup("new_card");
                    location.reload();
                    // document.getElementById(`card_request_${chat_id}_${card_id}`).style.display = 'none';
                }
            } else {
                CVV.style.border = "2px red solid";
            }
        } else {
            expire_date.style.border = "2px red solid";
        }
    } else {
        card_number.style.border = "2px red solid";
    }
}

async function decline_new_card(chat_id, card_id) {
    const userConfirmed_2= window.confirm("Are you sure you want to delete?");
    let response;
    if (userConfirmed_2) {
        response = await post_request('/decline_new_card', {
            "chat_id": chat_id,
            "card_id": card_id
        })
        if (response.ok) {
            location.reload();
            // document.getElementById(`card_request_${chat_id}_${card_id}`).style.display = 'none';
        }
    }
}

