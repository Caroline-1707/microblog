# Сервис микроблогов (Twitter-like)

Бэкенд-часть корпоративного сервиса микроблогов с функционалом публикации твитов, лайков и подписок.

## 📌 Оглавление

- [Особенности](#-особенности)
- [Технологии](#-технологии)
- [Установка](#-установка)
- [Конфигурация](#-конфигурация)
- [API Endpoints](#-api-endpoints)
- [Примеры запросов](#-примеры-запросов)
- [Тестирование](#-тестирование)
- [Демо-данные](#-демо-данные)

## 🌟 Особенности

✅ Публикация твитов с медиавложениями  
✅ Лайки  
✅ Подписки на пользователей  
✅ Персональная лента новостей  
✅ Swagger-документация  
✅ Готовый Docker-образ  

## 🛠 Технологии

- **Backend**: Python 3.9, Flask
- **Database**: PostgreSQL
- **Документация**: Swagger UI
- **Контейнеризация**: Docker, Docker Compose

## 🚀 Установка

### Требования:
- Docker 20.10+
- Docker Compose 2.0+

1. Клонируйте репозиторий:
```bash
git clone https://github.com/Caroline-1707/microblog.git
cd microblog
```
2. Запустите сервис:

```bash
docker-compose up -d
```
3. Приложение будет доступно:
```
    Фронтенд: http://localhost:5000

    API Docs: http://localhost:5000/api/docs
```
## ⚙ Конфигурация

### Настройки окружения (через .env):
```
DATABASE_URL=postgresql://postgres:postgres@db:5432/microblog
SECRET_KEY=ваш-секретный-ключ
```
## 📡 API Endpoints
```
| Метод  | Эндпоинт                | Описание                        |
|--------|-------------------------|---------------------------------|
| POST   | /api/tweets             | Создать твит                    |
| DELETE | /api/tweets/{id}        | Удалить твит                    |
| POST   | /api/tweets/{id}/likes  | Лайкнуть твит                   |
| DELETE | /api/tweets/{id}/likes  | Убрать лайк                     |
| POST   | /api/medias             | Загрузить медиа                 |
| GET    | /api/tweets             | Получить ленту твитов           |
| POST   | /api/users/{id}/follow  | Подписаться на пользователя     |
| DELETE | /api/users/{id}/follow  | Отписаться                      |
```
### Полная документация доступна в Swagger UI.

## 💡 Примеры запросов
1. Создание твита
```bash
curl -X POST http://localhost:5000/api/tweets \
  -H "api-key: alice123" \
  -H "Content-Type: application/json" \
  -d '{"tweet_data": "Мой первый твит!"}'
```
2. Загрузка изображения
```bash
curl -X POST http://localhost:5000/api/medias \
  -H "api-key: alice123" \
  -F "file=@/путь/к/image.jpg"
```
## 🧪 Тестирование

### Запуск тестов:
```bash
docker-compose exec backend pytest tests/ -v
```
### Покрытие кода:
```bash
docker-compose exec backend pytest --cov=app tests/
```
## 🧑‍💻 Демо-данные

При старте с `CREATE_DEMO_DATA=True` создаются следующие пользователи:
```
| Имя       | API-ключ       |
|-----------|----------------|
| Maria     | maria123       |
| Mario     | mario456       |
| Catherine | catherine789   |
```
### Для авторизации введите любой ключ в форме на главной странице.
## 📄 Лицензия

MIT License. Подробнее в [LICENSE](LICENSE).