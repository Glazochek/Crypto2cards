const tg = window.Telegram.WebApp;
tg.BackButton.show();
tg.onEvent('backButtonClicked', () => {document.location.href = "/"})