const mini_block_loader = document.getElementById("mini_block_loader");
const tg = window.Telegram.WebApp;

tg.BackButton.show();
tg.onEvent('backButtonClicked', () => {
    window.location.href = "/";
})
tg.expand();
tg.disableVerticalSwipes()
tg.ready();

window.addEventListener('DOMContentLoaded', async function () {
    document.querySelectorAll('.loading-animation').forEach(element => {
        element.classList.remove('loading-animation');
    });
});

async function delete_card(card_id) {
    const userConfirmed = window.confirm("Are you sure you want to delete this card?");
    if (userConfirmed) {
        const response = await fetch(`/delete_card/${card_id}`,{
            method: 'POST',
            body: {"card_id": card_id}
        });
        if (response.ok) {
            const result = await response.json()
            if (result.status  === "success") {
                document.location.href = "/";
            }
        }
    }
}


function top_up() {
    document.location.href = `/top_up_page/false`;
}

async function update_balance(card_id) {
    const response = await fetch(`/request_update_balance/${card_id}`, {
            method: 'POST',
            body: {"card_id": card_id}
    });
    if (response.ok) {
        const result = await response.json()
        if (result.status  === "success") {
            window.alert("You successfully requested balance updating!")
        } else {
            window.alert("You already requested balance updating.")
        }
        document.location.href = "/";
    }
}

document.getElementById('copy_card_number').addEventListener('click', function(event) {
    event.preventDefault();
    navigator.clipboard.writeText(document.getElementById('card_number').innerText.replace(/\s+/g, ''))
        .then(() => alert('Copied to clipboard'));
});