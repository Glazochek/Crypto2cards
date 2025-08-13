
const save_changes = document.getElementById("save_changes")


save_changes.addEventListener("click", async function (event) {
    event.preventDefault();
    const ADMIN_LOGIN = document.getElementById("ADMIN_LOGIN")
    const ADMIN_PASSWORD = document.getElementById("ADMIN_PASSWORD")
    const CARD_COST_USDT = document.getElementById("CARD_COST_USDT")
    const MINIMUM_PAYMENT_AMOUNT_USDT = document.getElementById("MINIMUM_PAYMENT_AMOUNT_USDT")
    const TRANSACTION_FEE_PERCENT = document.getElementById("TRANSACTION_FEE_PERCENT")

    const new_settings = new FormData();
    new_settings.append('ADMIN_LOGIN', ADMIN_LOGIN.value);
    new_settings.append('ADMIN_PASSWORD', ADMIN_PASSWORD.value);
    new_settings.append('CARD_COST_USDT', CARD_COST_USDT.value);
    new_settings.append('MINIMUM_PAYMENT_AMOUNT_USDT', MINIMUM_PAYMENT_AMOUNT_USDT.value);
    new_settings.append('TRANSACTION_FEE_PERCENT', TRANSACTION_FEE_PERCENT.value);

    if (await fetch('/change_settings', {
        method: 'POST',
        body: new_settings
    }).then(res => res.ok)) {
        location.reload()
    }
})