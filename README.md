# Система аутентификации и авторизации

## Описание проекта

Собственная система аутентификации и авторизации на Django + DRF + PostgreSQL.

## Основные возможности

### Аутентификация
- Регистрация пользователей (email, пароль, ФИО)
- Вход в систему (email + пароль)
- Выход из системы
- Обновление профиля
- Мягкое удаление аккаунта
- JWT токены с автоматическим продлением

### Авторизация
- Ролевая модель доступа
- Гибкая система правил доступа
- Разграничение по объектам (свои / все)

## Схема базы данных

### Таблица users
Основная таблица пользователей системы.

| Поле | Тип | Описание |
|------|-----|----------|
| id | Integer | PK |
| email | String(254) | Уникальный email |
| password | String(128) | Хеш пароля |
| first_name | String(100) | Имя |
| last_name | String(100) | Фамилия |
| patronymic | String(100) | Отчество |
| is_active | Boolean | Активен ли аккаунт |
| is_staff | Boolean | Сотрудник |
| role_id | ForeignKey | Ссылка на роль |
| created_at | DateTime | Дата создания |
| updated_at | DateTime | Дата обновления |

### Таблица sessions
Хранение активных сессий пользователей (JWT токены).

| Поле | Тип | Описание |
|------|-----|----------|
| id | Integer | PK |
| user_id | ForeignKey | Ссылка на пользователя |
| token | String(512) | JWT токен |
| expires_at | DateTime | Срок действия |
| is_active | Boolean | Активна ли сессия |
| created_at | DateTime | Дата создания |

### Таблица roles
Роли пользователей в системе.

| Поле | Тип | Описание |
|------|-----|----------|
| id | Integer | PK |
| name | String(100) | Название роли |
| code | String(50) | Уникальный код |
| description | Text | Описание |
| is_admin | Boolean | Является админом |

### Таблица business_elements
Бизнес-элементы (объекты доступа).

| Поле | Тип | Описание |
|------|-----|----------|
| id | Integer | PK |
| name | String(100) | Название |
| code | String(50) | Уникальный код |
| description | Text | Описание |

### Таблица access_rules
Правила доступа роли к бизнес-элементу.

| Поле | Тип | Описание |
|------|-----|----------|
| id | Integer | PK |
| role_id | ForeignKey | Ссылка на роль |
| element_id | ForeignKey | Ссылка на элемент |
| can_read | Boolean | Чтение своих объектов |
| can_read_all | Boolean | Чтение всех объектов |
| can_create | Boolean | Создание |
| can_update | Boolean | Изменение своих |
| can_update_all | Boolean | Изменение всех |
| can_delete | Boolean | Удаление своих |
| can_delete_all | Boolean | Удаление всех |

## Логика проверки прав доступа

### Алгоритм проверки

1. Получаем роль пользователя
2. Наход��м правило доступа для запрошенного элемента
3. Проверяем право на действие:
   - Если есть право `*_all` -> разрешено для всех
   - Если есть право без `_all` -> разрешено только для своих (где owner = user.id)

### Примеры

**Чтение:**
- `can_read_all = True` -> читает все заказы
- `can_read = True` -> читает только свои заказы

**Изменение:**
- `can_update_all = True` -> изменяет любой заказ
- `can_update = True` -> изменяет только свои заказы

## API Endpoints

### Аутентификация
- `POST /api/auth/register/` - Регистрация
- `POST /api/auth/login/` - Вход
- `POST /api/auth/logout/` - Выход
- `GET /api/auth/profile/` - Профиль
- `PUT /api/auth/profile/` - Обновить профиль
- `DELETE /api/auth/delete/` - Удалить аккаунт
- `POST /api/auth/refresh/` - Обновить токен

### Управление доступом (только админ)
- `GET /api/auth/rules/` - Список правил
- `POST /api/auth/rules/` - Создать правило
- `GET /api/auth/roles/` - Список ролей
- `POST /api/auth/roles/` - Создать роль
- `GET /api/auth/elements/` - Список элементов
- `POST /api/auth/elements/` - Создать элемент

### Бизнес-объекты
- `GET /api/business/objects/` - Список объектов
- `POST /api/business/objects/` - Создать объект
- `GET /api/business/objects/<id>/` - Объект
- `PUT /api/business/objects/<id>/` - Обновить
- `DELETE /api/business/objects/<id>/` - Удалить
- `GET /api/business/my/` - Мои объекты
- `GET /api/business/public/` - Публичная инфо

## Тестовые пользователи

После запуска `python manage.py seed_data`:

| Email | Пароль | Роль |
|-------|--------|------|
| admin@test.com | admin123 | Администратор |
| manager@test.com | manager123 | Менеджер |
| user@test.com | user123 | Пользователь |

## Запуск

```bash
cd auth_system
pip install -r requirements.txt

# Настройка БД
createdb authdb
# или настроить переменные окружения

python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

## Примеры запросов

### Регистрация
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email": "test@test.com", "password": "pass123", "password_confirm": "pass123"}'
```

### Вход
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@test.com", "password": "admin123"}'
```

### Получить объекты
```bash
curl -X GET http://localhost:8000/api/business/objects/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Особенности реализации

- Используется JWT токен (без встроенной DRF аутентификации)
- Мягкое удаление пользователя (is_active = False)
- При logout сессия деактивируется
- При удалении аккаунта все сессии пользователя деактивируются
- Право "свои" проверяется по полю owner_id в объекте
- Для админа доступны все действия без ограничений