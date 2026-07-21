document.addEventListener("DOMContentLoaded", function () {
    const confirmationForms =
        document.querySelectorAll("form[data-confirm]");

    confirmationForms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const message =
                form.dataset.confirm || "この操作を実行しますか？";

            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });

    const countedTextareas =
        document.querySelectorAll("textarea[data-counter]");

    countedTextareas.forEach(function (textarea) {
        const counterId = textarea.dataset.counter;
        const counter = document.querySelector(`#${counterId}`);

        if (!counter) {
            return;
        }

        function updateCounter() {
            counter.textContent = textarea.value.length;
        }

        textarea.addEventListener("input", updateCounter);
        updateCounter();
    });
});
