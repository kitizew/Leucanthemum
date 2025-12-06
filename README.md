Сайт зараз активний

  https://sosnivka.pp.ua/
  
SOSNIVKA CITY — Web Platform & Minecraft Integration

SOSNIVKA CITY — це веб-платформа з авторизацією користувачів, інтеграцією з Minecraft-сервером та унікальним інтерфейсом у стилі Terminal.
Проєкт включає Django-бекенд, систему керування сесіями, модуль “Candle”, термінальний UI та автоматичну взаємодію з Minecraft.


Функціонал

  Авторизація через телефон, Telegram та email
  Власна система сесій (PhoneSession) з перевіркою через API
  Модуль Candle: створення повідомлень, підсилення , перегляд історії
  Інтеграція з Minecraft: whitelist-авторизація, статус, TPS {на данний момент не активний}
  Термінальний інтерфейс з ASCII-графікою та glitch-ефектами
  API для фронтенду та Telegram-бота:
  
    Авторизація
    
      /login/phone — логін через телефон
      /register/phone — реєстрація через телефон
      /register — реєстрація (email + пароль)
      /login — логін (username + password)

    Telegram інтеграція

      /telegram/finish — фіналізація верифікації з Telegram

    Сесія та профіль

      /check_session — перевірка валідності сесії
      /api/profile — профіль користувача

    Candle API

      /candles — список свічок
      /candles/create — створення свічки
      /candles/boost — збільшення сили свічки

    Інше

      /ping — тест серверу
