function handleEnterKeyPress(event) {
    if (event.key === 'Enter') {
        event.preventDefault();
        this.blur();
    }
}

function vibration(){
    if ("vibrate" in navigator) {
        navigator.vibrate(200);
    }
}

function hideKeyboardOnTouch() {
    const inputs = document.querySelectorAll('input, textarea');
    document.addEventListener('touchstart', (event) => {
        let isClickInside = false;
        inputs.forEach(input => {
            if (input.contains(event.target)) {
                isClickInside = true;
            }
        });

        if (!isClickInside) {
            document.activeElement.blur();
        }
    });
}


hideKeyboardOnTouch();