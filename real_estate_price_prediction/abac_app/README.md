# ЛР7. Атрибутная модель доступа (ABAC)

Самостоятельное приложение FastAPI с веб-интерфейсом.  
Домен: **заявки на работы** по рынку недвижимости Оренбурга (оценка, проверка объявлений, гео-аудит).

```bash
cd abac_app
docker compose up -d --build
```

Стенд: http://127.0.0.1:8001/ · Swagger: http://127.0.0.1:8001/docs

Остановка: `docker compose down`. Основной API, Vault и PostgreSQL **не нужны**.

## Роли и атрибуты

| Роль | Атрибуты | Может |
|------|----------|--------|
| Руководитель отдела (`head`) | `work_type`, район = любой | `view` всех заявок своего вида работ |
| Исполнитель (`executor`) | `work_type` + `district` | `view`, `change_status` заявок своего вида и района |
| Проверяющий (`reviewer`) | `district`, вид работ = любой | `view`, `confirm` только статус `done` по своему району |

Минимум **3 роли** и **3 атрибута**: `role`, `work_type`, `district` (+ `status` объекта).

## Политики не зашиты в код

Справочники сотрудников, заявок, ролей и допустимых действий лежат в  
`app/catalog.json`.  

Сценарий преподавателя: поменяли `work_type` или `district` у сотрудника в JSON →  
при следующей проверке он видит другие заявки **без перекомпиляции** и без правки Python.

Движок правил: `app/policy.py` (читает файл на каждый запрос).

## Сценарии для защиты

| Сотрудник | Заявка | Действие | Ожидается |
|-----------|--------|----------|-----------|
| Елена Смирнова (head, appraisal) | R-101 | view | Разрешено |
| Елена Смирнова | R-102 | view | Разрешено (другой район) |
| Елена Смирнова | R-302 | confirm | Запрет по роли |
| Павел Кузнецов (executor, appraisal, central) | R-101 | change_status | Разрешено |
| Павел Кузнецов | R-102 | view | Запрет по району |
| Игорь Орлов (reviewer, central) | R-302 | confirm | Разрешено (done + central) |
| Игорь Орлов | R-101 | confirm | Запрет по статусу |
| Игорь Орлов | R-201 | confirm | Запрет по району |

## Тесты без Docker

```bash
cd abac_app
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest -v test_access.py
```

Локальный запуск UI:

```bash
uvicorn app.main:app --port 8001
```
