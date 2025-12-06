// Кнопка "Увійти / Реєстрація" у шапці
document.getElementById("btn-auth").addEventListener("click", () => {
  // TODO: заміни на свій реальний шлях
  // Наприклад: window.location.href = "/auth/index.html";
  alert("Тут буде сторінка входу/реєстрації (auth). Можемо зробити її окремо пізніше 😉");
});

// Кнопка "Скопіювати IP"
document.getElementById("btn-copy-ip").addEventListener("click", async () => {
  const ip = document.getElementById("server-ip").textContent.trim();
  try {
    await navigator.clipboard.writeText(ip);
    alert("IP скопійовано в буфер обміну: " + ip);
  } catch (e) {
    alert("IP сервера: " + ip);
  }
});

// Кнопка "Що тут є?" — скрол до режимів
document.getElementById("btn-scroll-modes").addEventListener("click", () => {
  const section = document.getElementById("modes");
  if (section) section.scrollIntoView({ behavior: "smooth" });
});
