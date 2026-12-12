document.addEventListener("DOMContentLoaded", () => {
    const checkinButtons = document.querySelectorAll(".btn-toggle-checkin");

    checkinButtons.forEach(button => {
        button.addEventListener("click", async (e) => {
            e.preventDefault();
            const habitId = button.dataset.habitId;

            try {
                const response = await fetch(`/api/habits/${habitId}/toggle-today`, {
                    method: "POST"
                });

                if (!response.ok) {
                    alert("Ошибка при обновлении отметки");
                    return;
                }

                const data = await response.json();

                if (data.done_today) {
                    button.textContent = "Сделано ✓";
                    button.classList.add("btn-done");
                    button.classList.remove("btn-pending");
                } else {
                    button.textContent = "Отметить";
                    button.classList.add("btn-pending");
                    button.classList.remove("btn-done");
                }

                const streakElem = document.getElementById(`streak-${habitId}`);
                if (streakElem) {
                    streakElem.textContent = `${data.streak} дн.`;
                }

                const counterElem = document.getElementById("completed-today-count");
                if (counterElem) {
                    counterElem.textContent = data.completed_today_count;
                }
            } catch (err) {
                console.error(err);
                alert("Сетевая ошибка при отправке запроса");
            }
        });
    });
});