const cryptoButtons = document.querySelectorAll('.crypto-buttons .button');
const networkContainer = document.getElementById('network-container');
const networkTitle = document.getElementById('network-title');
const cryptoName = document.getElementById('crypto-name');

const payment_amount = document.getElementById("card-form-2")
const amount = document.getElementById("amount")

const crypto_btn = document.getElementById('crypto_btn_submit')
const form_scroll_block = document.getElementsByClassName("form_scroll_block")[0];

const error_text_blocks = document.getElementsByClassName("error_text")

let is_add_card;
const formData = null;
const data = {};
let data_to_card = {}

const tg = window.Telegram.WebApp;
tg.BackButton.show();
tg.onEvent('backButtonClicked', () => {goBack()})

let goBack = () => {
    window.location.href = "/";
}

function moveBlockLeftBy(block, value) {
    const transform = getComputedStyle(block).transform;
    const currentX = transform !== 'none'
        ? parseFloat(transform.match(/matrix.*\((.+)\)/)[1].split(', ')[4])
        : 0;
    block.style.transform = `translateX(${currentX + value*(window.innerWidth)}px)`;
}


window.addEventListener('DOMContentLoaded', async function () {
    preloader_block.style.display = "none";
});

payment_amount.addEventListener('submit', async function (e) {
    e.preventDefault();

    if (/^\d+$/.test(amount.value)) {

        if ((minimum_amount <= amount.value) && (amount.value <= maximum_amount)) {
            error_text_blocks[0].style.display = "none";

            const formData = new FormData(this);
            formData.forEach((value, key) => {
                data[key] = value;
            });

            moveBlockLeftBy(form_scroll_block, -1);
            goBack = () => {
                moveBlockLeftBy(form_scroll_block, 1);
                goBack = () => {
                    window.location.href = "/";
                }
            }
        } else {
            error_text_blocks[0].style.display = "flex";
            if (minimum_amount <= amount.value) {
                error_text_blocks[0].innerText = "Incorrect amount! It's more than allowed."

            } else {
                error_text_blocks[0].innerText = "Incorrect amount! It's below minimum."
            }
        }
    } else {
            error_text_blocks[0].style.display = "flex";
            error_text_blocks[0].innerText = "Incorrect format, write only numbers!"
        }


});


const cryptoNetworks = {
    USDT: ['ARBITRUM', 'AVALANCHE', 'BSC', 'ETH', 'POLYGON', 'SOL', 'TON', 'TRON'],
    ETH: ['ETH', 'ARBITRUM', 'BSC'],
    TRX: ['TRON'],
    SOL: ['SOL'],
};


cryptoButtons.forEach(button => {
    button.addEventListener('click', (event) => {
        event.preventDefault();
        cryptoButtons.forEach(btn => btn.classList.remove('active'));
        button.classList.add('active');

        data['crypto'] = null;
        data['network'] = null;

        const selectedCrypto = button.getAttribute('data-crypto');
        cryptoName.textContent = selectedCrypto;

        updateNetworkButtons(selectedCrypto);

        networkTitle.classList.remove('hidden');
        networkContainer.classList.remove('hidden');
    });
});

function updateNetworkButtons(crypto) {
    networkContainer.innerHTML = '';
    const networks = cryptoNetworks[crypto] || [];

    networks.forEach(network => {
        const networkButton = document.createElement('button');
        networkButton.className = 'button';
        networkButton.type = 'button';
        networkButton.textContent = network;

        networkButton.onclick = function (event) {
            event.preventDefault();

            const networkButtons = networkContainer.querySelectorAll('.button');
            networkButtons.forEach(btn => btn.classList.remove('active'));
            networkButton.classList.add('active');

            crypto_btn.onclick = async function (event) {
                event.preventDefault();
                goBack = () => {};
                preloader_block.style.display = "flex";

                data['crypto'] = crypto;
                data['network'] = network;
                data_to_card["balance"] = data['amount'];

                const formData_1 = new FormData();
                formData_1.append('amount', data["amount"]);
                formData_1.append('crypto', data["crypto"]);
                formData_1.append('network', data["network"]);

                const response = await fetch('/request_payment', {
                    method: 'POST',
                    body: formData_1
                });

                if (response.ok) {
                    let results = await response.json()
                    if (results.status !== "failed") {
                        document.location.href = `/payment/${results.order_id}`
                    }
                }
            };
        };
        networkContainer.appendChild(networkButton);
    });
}

