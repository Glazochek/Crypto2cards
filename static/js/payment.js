function showTimeToExpiration(expirationTimestamp, div) {
    function updateTimer() {
        const now = Math.floor(Date.now() / 1000);
        const timeLeft = expirationTimestamp - now;

        if (timeLeft <= 0) {
            div.textContent = "Invoice expired";
            clearInterval(timerInterval);
            return;
        }

        const minutes = Math.floor((timeLeft % 3600) / 60);
        const seconds = timeLeft % 60;

        div.textContent = `Time remaining: ${Math.floor(minutes / 10)}${minutes % 10}:${Math.floor(seconds / 10)}${seconds % 10}`;
    }

    updateTimer();
    const timerInterval = setInterval(updateTimer, 1000);
}


showTimeToExpiration(expired_at, document.getElementById("payment_time"));

document.getElementById('topUpButton').addEventListener('click', async function (event) {
    event.preventDefault();
    const payment_data = new FormData();
    payment_data.append('order_id', order_id);
    payment_data.append('uuid', uuid);
    payment_data.append('amount', usdt_amount);
    const response = await fetch('/top_up_card', { method: 'POST', body: payment_data });
    if (response.ok && (await response.json()).status === "done") {
        window.location.href = `/transaction/${order_id}`;
    } else alert("Payment is not successful");
});


async function cancel_payment () {
    if (window.confirm("Are you sure you want to cancel payment?")) {
        const cancel_payment_data = new FormData();
        cancel_payment_data.append('order_id', order_id);
        if (await fetch('/cancel_payment', {
            method: 'POST',
            body: cancel_payment_data
        }).then(res => res.ok)) {
            window.location.href = "/";
        }
    }
}

document.getElementById('cancelButton').addEventListener('click', async function (event){
    event.preventDefault(event);
    await cancel_payment();
});

const tg = window.Telegram.WebApp;

tg.onEvent('backButtonClicked', async function (event){
    await cancel_payment();
});

tg.BackButton.show();

document.getElementById('copy_pay_amount').addEventListener('click', function(event) {
    event.preventDefault();
    navigator.clipboard.writeText(amount)
        .then(() => alert('Copied to clipboard'));
});

 document.getElementById('copy_crypto_address').addEventListener('click', function(event) {
    event.preventDefault();
    navigator.clipboard.writeText(address)
        .then(() => alert('Copied to clipboard'));
});
