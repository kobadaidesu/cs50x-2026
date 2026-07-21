document.addEventListener("DOMContentLoaded", function () {
    const greetingButton = document.querySelector("#greeting-button");
    const greetingMessage = document.querySelector("#greeting-message");
    const themeButton = document.querySelector("#theme-button");

    if (greetingButton && greetingMessage) {
        greetingButton.addEventListener("click", function () {
            const currentHour = new Date().getHours();
            let message;

            if (currentHour < 12) {
                message = "おはようございます。今日も学習を進めましょう！";
            }
            else if (currentHour < 18) {
                message = "こんにちは。ポートフォリオへようこそ！";
            }
            else {
                message = "こんばんは。サイトを見ていただきありがとうございます！";
            }

            greetingMessage.textContent = message;
        });
    }

    if (themeButton) {
        themeButton.addEventListener("click", function () {
            document.body.classList.toggle("dark-mode");

            if (document.body.classList.contains("dark-mode")) {
                themeButton.textContent = "ライトモードに戻す";
            }
            else {
                themeButton.textContent = "ダークモードを切り替える";
            }
        });
    }
});
