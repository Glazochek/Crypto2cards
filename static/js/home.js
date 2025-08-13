const preloader_block = document.getElementById('preloader_block');
const background_block = document.getElementsByClassName('background_block')[0];
const container = document.getElementsByClassName('container')[0];
const welcome_text = document.getElementById('first_row');
const tg = window.Telegram.WebApp;

const mini_block_loader = document.getElementById("mini_block_loader");

const card_1 = document.getElementsByClassName("card")[0];
const card_2 = document.getElementsByClassName("card")[1];

const all_card_btn = document.getElementById("all-card-btn")
const cards_block = document.getElementById("cards_block")
const card_template = document.getElementsByClassName('card')[0];

const notification_block = document.getElementById('notification_block');
const red_number = document.getElementById('red_number')
const no_notifications = document.getElementById("no_notifications");

const more_block = document.getElementById('more_block');
const dark_background = document.getElementById('dark_background');

const transaction_template = document.getElementsByClassName('transaction')[0];


tg.expand();
tg.BackButton.hide();
tg.disableVerticalSwipes()
tg.ready();

const initData = parseInitData(tg.initData);
const user = initData.user;
const chat_id = user.id;
const username = user.username;

function parseInitData(initData) {
    const params = new URLSearchParams(initData);
    const data = {};

    params.forEach((value, key) => {
        try {
            data[key] = JSON.parse(decodeURIComponent(value));
        } catch (e) {
            data[key] = decodeURIComponent(value);
        }
    });

    return data;
}

async function GetUserData() {
    const formData = new FormData();
    formData.append('chat_id', chat_id);
    formData.append('username', username);

    const response = await fetch('/user_data', {
        method: 'POST',
        body: formData
    });

    if (response.ok) {

        const result = await response.json();
        const chat_id = result.chat_id;

        if (result.access === "authorized") {
            const redirect_url = result.redirect_url
            if (redirect_url) {
                document.location.href = redirect_url;
            } else {
                const username = result.full_name;
                const cards = result.cards;
                const cards_history = result.cards_history;
                const notifications = result.notifications;
                const num_new_ntfs = result.new_num_ntfs
                const cards_num = cards.length;

                welcome_text.innerText = `${username}`

                if (cards_num > 0) {
                    if (cards_num > 2) {
                        all_card_btn.style.display = "block";
                    }

                    for (let i = 0; i < cards_num - 1; i++) {
                        cards_block.appendChild(card_template.cloneNode(true));
                    }
                    const cards_blocks = document.getElementsByClassName("card");

                    for (let i = 0; i < cards_num; i++) {
                        if (i === 0 || i === 1) {
                            cards_blocks[i].style.display = "flex";
                        } else {
                            cards_blocks[i].style.display = "none";
                        }

                        let card_color = cards_blocks[i].getElementsByClassName("card_image")[0].getElementsByTagName("rect")[0]
                        card_color.setAttribute("fill", cards[i][7]);

                        if (cards[i][2] === "pending") {
                            let card_number = cards_blocks[i].getElementsByClassName("card_number")[0];
                            cards_blocks[i].getElementsByClassName("card_balance")[0].innerText = '$ ' + formatNumberWithSpaces(`${cards[i][6]}`);

                            card_number.innerText = 'Pending...';
                            card_number.style.color = "orange";
                            cards_blocks[i].onclick = null;
                        } else {
                            cards_blocks[i].onclick = function () {
                                mini_block_loader.style.transform = "translateY(0vh)";
                                document.location.href = `/card/${cards[i][0]}`;
                            }
                            cards_blocks[i].getElementsByClassName("card_number")[0].innerText = transformCreditCardNumber(`${cards[i][3]}`);
                            cards_blocks[i].getElementsByClassName("card_balance")[0].innerText = '$ ' + formatNumberWithSpaces(`${cards[i][6]}`);
                        }

                        if (cards_blocks.length >= 2) {
                            cards_blocks[1].classList.remove("stylish_line")
                        }
                        cards_blocks[cards_blocks.length - 1].classList.remove("stylish_line")
                    }
                } else {
                    const first_card = document.getElementsByClassName("card")[0];
                    first_card.style.display = "none";
                    const no_cards = document.getElementById("no_cards");
                    no_cards.style.display = "flex";
                }

                if (notifications.length > 0) {
                    if (num_new_ntfs > 0) {
                        red_number.innerText = `${num_new_ntfs}`;
                        red_number.style.display = "flex";
                    }

                    const notifications_template = document.getElementsByClassName('notification')[0];
                    notifications_template.style.display = "flex";

                    for (let i = 0; i < notifications.length - 1; i++) {
                        const notifications_block = document.getElementsByClassName("ntfs_list")[0]
                        notifications_block.appendChild(notifications_template.cloneNode(true));
                    }
                    const notifications_divs = document.getElementsByClassName("notification");
                    for (let i = 0; i < notifications.length; i++) {
                        notifications_divs[i].getElementsByClassName("txt")[0].innerText = `${notifications[i][2]}`;
                        notifications_divs[i].getElementsByClassName("date")[0].innerText = `${notifications[i][4]}`;
                        if (notifications[i][3] === 'false') {
                            notifications_divs[i].classList.add("new_notification");
                        }
                    }

                } else {

                    no_notifications.style.display = "flex";
                }

                if (cards_history.length > 0) {
                    for (let i = 0; i < cards_history.length - 1; i++) {
                        const transaction_block = document.getElementsByClassName("history")[0]
                        transaction_block.appendChild(transaction_template.cloneNode(true));
                    }
                    const transactions = document.getElementsByClassName("transaction");
                    for (let i = 0; i < cards_history.length; i++) {
                        transaction_name = transactions[i].getElementsByClassName("transaction_name")[0]
                        transaction_date = transactions[i].getElementsByClassName("transaction_date")[0]
                        transaction_amount = transactions[i].getElementsByClassName("amount")[0]

                        if (cards_history[i][0] === "Top up") {
                            transaction_name.innerText = `${cards_history[i][0]}`;
                            transaction_date.innerText = `${cards_history[i][4]}`;
                            transaction_amount.innerText = '$ ' + formatNumberWithSpaces(`${cards_history[i][2]}`);
                            transactions[i].onclick = function () {
                                document.location.href = `/transaction/@${cards_history[i][1]}`
                            }
                        } else {
                            transaction_name.innerText = `${cards_history[i][0]}`;
                            transaction_date.innerText = `${cards_history[i][1]}`;
                        }
                    }
                } else {
                    const no_history = document.getElementById("no_history");
                    transaction_template.style.display = "none";
                    no_history.style.display = "flex";
                }
                document.querySelectorAll('.loading-animation').forEach(element => {
                    element.classList.remove('loading-animation');
                });
            }
        } else {
            document.location.href = "/non_authorized";
        }
    }
}

function transformCreditCardNumber(cardNumber) {
    const cardString = cardNumber.toString();
    const firstFour = cardString.slice(0, 4);
    const lastFour = cardString.slice(-4);
    const masked = '**** ****';
    return `${firstFour} ${masked} ${lastFour}`;
}

function formatNumberWithSpaces(number) {
    const [integer, decimal] = number.toString().split('.');
    const formattedInteger = integer.replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
    return decimal ? `${formattedInteger},${decimal}` : formattedInteger;
}

window.addEventListener('DOMContentLoaded', async function () {
    const images = document.querySelectorAll('img');
    const promises = Array.from(images).map(img =>
        new Promise(resolve => {
            if (img.complete) {
                resolve(); // Already loaded
            } else {
                img.onload = img.onerror = resolve; // Handle load or error
            }
        })
    );

    await GetUserData();
});

async function notifications_open() {
    dark_background.style.display = "flex";
    dark_background.onclick = function () {
        notifications_close();
    };
    notification_block.style.transform = `translateX(0)`;
    red_number.style.display = "none";
    tg.BackButton.show();
    tg.onEvent('backButtonClicked', () => {notifications_close()})

    const formData = new FormData();
    const response = await fetch('/notifications_viewed', {
        method: 'POST',
        body: formData
    });
}

function notifications_close() {
    dark_background.style.display = "none";
    notification_block.style.transform = `translateX(100vw)`;
    tg.BackButton.hide();
    document.querySelectorAll('.notification').forEach(element => {
        element.classList.remove('new_notification');
    });
}



async function more_open() {
    dark_background.style.display = "flex";
    dark_background.onclick = function () {
        more_close();
    };
    more_block.style.transform = `translateX(0)`;
    tg.BackButton.show();
    tg.onEvent('backButtonClicked', () => {
        more_close()
    })
}

function more_close() {
    dark_background.style.display = "none";
    more_block.style.transform = `translateX(-100vw)`;
    tg.BackButton.hide();
}


function add_card_page() {
    mini_block_loader.style.transform = "translateY(0vh)";
    document.location.href = "/top_up_page/true";
}

function all_cards() {
    const cards_list = document.getElementsByClassName('card');
    if (cards_list.length > 2 && cards_list[2].style.display === "none") {

        cards_list[1].classList.add("stylish_line")
        for (let i = 2; i < cards_list.length; i++) {
            cards_list[i].style.display = "flex";
        }

        all_card_btn.innerText = "Less cards";
    } else {
        cards_list[1].classList.remove("stylish_line")
        for (let i = 2; i < cards_list.length; i++) {
            cards_list[i].style.display = "none";
        }
        all_card_btn.innerText = "All cards";
    }
}


