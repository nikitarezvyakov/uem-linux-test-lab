# Ручные тест-кейсы UEM Linux Endpoint Test Lab

## Введение

Этот документ содержит ручные тест-кейсы для проверки функциональности UEM системы.
Тест-кейсы предназначены для QA инженеров и могут выполняться в дополнение к автоматическим тестам.

---

## Test Suite 1: Server Setup & Health

### TC-SH-001: Проверка запуска UEM Server

**Цель**: Убедиться, что UEM Server корректно запускается

**Prerequisite**: Docker установлен

**Шаги**:
1. Открыть терминал
2. Перейти в директорию проекта: `cd uem-test-lab`
3. Запустить сервер: `make start`
4. Подождать 10 секунд
5. Проверить статус: `make status`

**Ожидаемый результат**:
- Сервер запустился без ошибок
- Вывод команды `make status` показывает:
  ```json
  {
    "status": "online",
    "version": "1.0.0",
    "total_endpoints": 0,
    "active_endpoints": 0,
    "total_policies": 0
  }
  ```

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-SH-002: Проверка Web UI

**Цель**: Убедиться, что Web UI доступен

**Prerequisite**: Server запущен (TC-SH-001)

**Шаги**:
1. Открыть браузер
2. Перейти по адресу: `http://localhost:8000`
3. Проверить отображение страницы

**Ожидаемый результат**:
- Страница загружается без ошибок
- Отображается заголовок "UEM Server - Linux Endpoint Management"
- Видны ссылки на API Documentation, Server Status, Endpoints, Policies

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-SH-003: Проверка API Documentation

**Цель**: Убедиться, что Swagger UI работает

**Prerequisite**: Server запущен

**Шаги**:
1. Открыть браузер
2. Перейти по адресу: `http://localhost:8000/docs`
3. Проверить список endpoints
4. Развернуть endpoint `POST /enroll`

**Ожидаемый результат**:
- Swagger UI загружается
- Отображаются все API endpoints
- Можно раскрыть детали endpoints
- Видна схема данных для EnrollRequest

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

## Test Suite 2: Endpoint Enrollment

### TC-EN-001: Регистрация нового endpoint через API

**Цель**: Проверить регистрацию endpoint через REST API

**Prerequisite**: Server запущен

**Тестовые данные**:
```json
{
  "endpoint_id": "manual-test-001",
  "hostname": "test-laptop-01",
  "ip_address": "192.168.1.50",
  "os_version": "Ubuntu 22.04",
  "agent_version": "1.0.0",
  "metadata": {"test": "manual"}
}
```

**Шаги**:
1. Открыть терминал
2. Выполнить команду:
```bash
curl -X POST http://localhost:8000/enroll \
  -H "Content-Type: application/json" \
  -d '{
    "endpoint_id": "manual-test-001",
    "hostname": "test-laptop-01",
    "ip_address": "192.168.1.50",
    "os_version": "Ubuntu 22.04",
    "agent_version": "1.0.0",
    "metadata": {"test": "manual"}
  }'
```
3. Проверить ответ сервера

**Ожидаемый результат**:
- HTTP Status: 200 OK
- Response body:
  ```json
  {
    "success": true,
    "message": "Endpoint enrolled successfully",
    "endpoint_id": "manual-test-001"
  }
  ```

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-EN-002: Проверка отображения endpoint в списке

**Цель**: Убедиться, что зарегистрированный endpoint появился в системе

**Prerequisite**: TC-EN-001 выполнен успешно

**Шаги**:
1. Выполнить команду: `curl http://localhost:8000/endpoints | jq`
2. Найти endpoint с id "manual-test-001"

**Ожидаемый результат**:
- Endpoint присутствует в списке
- Все поля заполнены корректно
- `hostname`: "test-laptop-01"
- `status`: "active"
- `enrolled_at` содержит текущую дату

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-EN-003: Re-enrollment существующего endpoint

**Цель**: Проверить повторную регистрацию

**Prerequisite**: TC-EN-001 выполнен

**Шаги**:
1. Повторно выполнить команду из TC-EN-001
2. Проверить ответ

**Ожидаемый результат**:
- HTTP Status: 200 OK
- Message содержит "re-enrolled"
- Endpoint обновлен в базе (проверить через GET /endpoints)

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

## Test Suite 3: Policy Management

### TC-POL-001: Создание Hostname Policy

**Цель**: Создать политику изменения hostname

**Prerequisite**: Server запущен, есть зарегистрированный endpoint

**Тестовые данные**:
```json
{
  "name": "Test Hostname Change",
  "policy_type": "hostname",
  "target_endpoint": "manual-test-001",
  "configuration": {
    "hostname": "new-test-hostname"
  }
}
```

**Шаги**:
1. Выполнить:
```bash
curl -X POST http://localhost:8000/policies \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Hostname Change",
    "policy_type": "hostname",
    "target_endpoint": "manual-test-001",
    "configuration": {"hostname": "new-test-hostname"}
  }'
```
2. Сохранить `policy_id` из ответа

**Ожидаемый результат**:
- HTTP Status: 200 OK
- Response содержит:
  - `policy_id`: UUID
  - `name`: "Test Hostname Change"
  - `status`: "active"

**Фактический результат**: _____________

**policy_id**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-POL-002: Создание Package Policy (Install)

**Цель**: Создать политику установки пакета

**Prerequisite**: Server запущен

**Шаги**:
1. Выполнить:
```bash
curl -X POST http://localhost:8000/policies \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Install Curl",
    "policy_type": "package",
    "configuration": {
      "action": "install",
      "package": "curl"
    }
  }'
```

**Ожидаемый результат**:
- HTTP Status: 200 OK
- Policy создана с типом "package"
- target_endpoint: null (для всех endpoints)

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-POL-003: Создание Service Policy

**Цель**: Создать политику управления сервисом

**Prerequisite**: Server запущен

**Шаги**:
1. Выполнить:
```bash
curl -X POST http://localhost:8000/policies \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Enable SSH Service",
    "policy_type": "service",
    "configuration": {
      "action": "enable",
      "service": "ssh"
    }
  }'
```

**Ожидаемый результат**:
- HTTP Status: 200 OK
- Policy создана с типом "service"

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-POL-004: Попытка создания политики с неверным типом

**Цель**: Проверить валидацию типа политики

**Prerequisite**: Server запущен

**Шаги**:
1. Выполнить:
```bash
curl -X POST http://localhost:8000/policies \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Invalid Policy",
    "policy_type": "invalid_type",
    "configuration": {}
  }'
```

**Ожидаемый результат**:
- HTTP Status: 400 Bad Request
- Error message: "Invalid policy type"

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-POL-005: Просмотр списка политик

**Цель**: Получить список всех политик

**Prerequisite**: Созданы политики из TC-POL-001, TC-POL-002, TC-POL-003

**Шаги**:
1. Выполнить: `curl http://localhost:8000/policies | jq`
2. Посчитать количество политик

**Ожидаемый результат**:
- HTTP Status: 200 OK
- Список содержит минимум 3 политики
- Каждая политика имеет все обязательные поля

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-POL-006: Удаление политики

**Цель**: Удалить существующую политику

**Prerequisite**: Есть policy_id из TC-POL-001

**Шаги**:
1. Выполнить: `curl -X DELETE http://localhost:8000/policies/{policy_id}`
   (заменить {policy_id} на реальный ID)
2. Проверить ответ
3. Попробовать получить удаленную политику: `curl http://localhost:8000/policies/{policy_id}`

**Ожидаемый результат**:
- DELETE возвращает: `{"success": true, "message": "Policy deleted successfully"}`
- GET возвращает: 404 Not Found

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

## Test Suite 4: Agent Operations

### TC-AG-001: Проверка работы агента в Docker

**Цель**: Убедиться, что агент работает в контейнере

**Prerequisite**: `make start` выполнен

**Шаги**:
1. Проверить статус контейнера: `docker-compose ps`
2. Проверить логи агента: `docker-compose logs endpoint-1 | tail -20`
3. Проверить, что endpoint зарегистрировался: `curl http://localhost:8000/endpoints | jq`

**Ожидаемый результат**:
- Контейнер endpoint-1 в статусе "Up"
- В логах видно: "UEM Agent initialized" и "Enrollment successful"
- В списке endpoints есть endpoint с hostname "endpoint-1"

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-AG-002: Проверка Heartbeat

**Цель**: Убедиться, что агент отправляет heartbeat

**Prerequisite**: TC-AG-001 выполнен

**Шаги**:
1. Выполнить: `docker-compose logs endpoint-1 | grep -i heartbeat`
2. Подождать 2 минуты
3. Снова проверить логи
4. Проверить last_heartbeat у endpoint: `curl http://localhost:8000/endpoints | jq '.[0].last_heartbeat'`

**Ожидаемый результат**:
- В логах регулярно появляются записи "Heartbeat sent successfully"
- Timestamp в last_heartbeat обновляется
- Интервал ~60 секунд

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-AG-003: Проверка лог-файла агента

**Цель**: Убедиться, что логирование работает

**Prerequisite**: Агент запущен в Docker

**Шаги**:
1. Войти в контейнер: `docker-compose exec endpoint-1 bash`
2. Проверить лог: `cat /var/log/uem-agent.log`
3. Проверить state file: `cat /var/lib/uem-agent/state.json`
4. Выйти: `exit`

**Ожидаемый результат**:
- Файл `/var/log/uem-agent.log` существует и содержит записи
- Файл `/var/lib/uem-agent/state.json` содержит endpoint_id
- endpoint_id - валидный UUID

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

## Test Suite 5: End-to-End Scenarios

### TC-E2E-001: Полный цикл: Регистрация → Политика → Применение

**Цель**: Проверить полный цикл работы системы

**Prerequisite**: Система запущена

**Шаги**:
1. Получить endpoint_id любого endpoint: `curl http://localhost:8000/endpoints | jq '.[0].endpoint_id'`
2. Создать политику для этого endpoint (hostname change)
3. Подождать 60-90 секунд (heartbeat интервал)
4. Проверить логи агента на предмет выполнения политики
5. Проверить policy_executions: `docker-compose exec uem-server sqlite3 /app/data/uem_server.db "SELECT * FROM policy_executions;"`

**Ожидаемый результат**:
- Политика создана успешно
- В логах агента: "Executing policy ... (type: hostname)"
- В таблице policy_executions есть запись со статусом "success" или "failed"

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-E2E-002: Множественные endpoints получают политику

**Цель**: Проверить распространение политики на все endpoints

**Prerequisite**: Запущены 3 endpoint контейнера

**Шаги**:
1. Проверить количество endpoints: `curl http://localhost:8000/endpoints | jq '. | length'`
2. Создать политику БЕЗ target_endpoint (для всех):
```bash
curl -X POST http://localhost:8000/policies \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Global Policy",
    "policy_type": "service",
    "configuration": {"action": "status", "service": "ssh"}
  }'
```
3. Подождать 90 секунд
4. Проверить логи всех endpoints:
   - `docker-compose logs endpoint-1 | grep "Executing policy"`
   - `docker-compose logs endpoint-2 | grep "Executing policy"`
   - `docker-compose logs endpoint-3 | grep "Executing policy"`

**Ожидаемый результат**:
- Все 3 endpoint получили и попытались выполнить политику
- В логах каждого endpoint есть запись о получении политики

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

## Test Suite 6: Negative Testing

### TC-NEG-001: Heartbeat от незарегистрированного endpoint

**Цель**: Проверить обработку heartbeat от неизвестного endpoint

**Prerequisite**: Server запущен

**Шаги**:
1. Отправить heartbeat:
```bash
curl -X POST http://localhost:8000/heartbeat \
  -H "Content-Type: application/json" \
  -d '{
    "endpoint_id": "unknown-endpoint-999",
    "status": "active"
  }'
```

**Ожидаемый результат**:
- HTTP Status: 404 Not Found
- Error: "Endpoint not found"

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-NEG-002: Enrollment с некорректными данными

**Цель**: Проверить валидацию входных данных

**Prerequisite**: Server запущен

**Шаги**:
1. Попытаться зарегистрировать endpoint с пустым hostname:
```bash
curl -X POST http://localhost:8000/enroll \
  -H "Content-Type: application/json" \
  -d '{
    "endpoint_id": "test-002",
    "hostname": "",
    "ip_address": "192.168.1.1",
    "os_version": "Linux",
    "agent_version": "1.0.0"
  }'
```

**Ожидаемый результат**:
- HTTP Status: 422 Unprocessable Entity
- Validation error для поля hostname

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-NEG-003: Получение несуществующего endpoint

**Цель**: Проверить обработку запроса несуществующего ресурса

**Prerequisite**: Server запущен

**Шаги**:
1. Выполнить: `curl http://localhost:8000/endpoints/nonexistent-id-12345`

**Ожидаемый результат**:
- HTTP Status: 404 Not Found
- Error message: "Endpoint not found"

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

## Test Suite 7: Database & Persistence

### TC-DB-001: Проверка сохранения данных в БД

**Цель**: Убедиться, что данные сохраняются в SQLite

**Prerequisite**: Server запущен, есть зарегистрированные endpoints

**Шаги**:
1. Войти в контейнер сервера: `docker-compose exec uem-server bash`
2. Проверить базу данных:
```bash
cd /app/server
sqlite3 uem_server.db
.tables
SELECT COUNT(*) FROM endpoints;
SELECT COUNT(*) FROM policies;
.quit
```
3. Выйти: `exit`

**Ожидаемый результат**:
- Файл БД существует
- Таблицы созданы: endpoints, policies, policy_executions
- В таблицах есть данные

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-DB-002: Persistence после перезапуска

**Цель**: Проверить, что данные сохраняются после перезапуска

**Prerequisite**: Есть зарегистрированные endpoints

**Шаги**:
1. Запомнить количество endpoints: `curl http://localhost:8000/endpoints | jq '. | length'`
2. Остановить систему: `make stop`
3. Запустить снова: `make start`
4. Подождать 10 секунд
5. Проверить endpoints снова: `curl http://localhost:8000/endpoints | jq '. | length'`

**Ожидаемый результат**:
- Количество endpoints совпадает
- Данные не потеряны
- Endpoints сохранили свои ID

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

## Test Suite 8: Monitoring & Observability

### TC-MON-001: Проверка метрик в /status

**Цель**: Убедиться, что endpoint статус отображает актуальные данные

**Prerequisite**: Система работает с несколькими endpoints и политиками

**Шаги**:
1. Получить статус: `curl http://localhost:8000/status | jq`
2. Вручную подсчитать endpoints: `curl http://localhost:8000/endpoints | jq '. | length'`
3. Вручную подсчитать policies: `curl http://localhost:8000/policies | jq '. | length'`

**Ожидаемый результат**:
- total_endpoints соответствует реальному количеству
- total_policies соответствует реальному количеству
- active_endpoints ≤ total_endpoints

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

### TC-MON-002: Проверка логов сервера

**Цель**: Убедиться, что сервер логирует события

**Prerequisite**: Server работает

**Шаги**:
1. Просмотреть логи: `docker-compose logs uem-server | tail -50`
2. Зарегистрировать новый endpoint (TC-EN-001)
3. Снова проверить логи: `docker-compose logs uem-server | tail -20`

**Ожидаемый результат**:
- В логах видны записи о enrollment
- Уровень логирования INFO
- Timestamps корректные

**Фактический результат**: _____________

**Статус**: ☐ Pass ☐ Fail

---

## Приложение A: Test Execution Checklist

### Pre-test Setup
- ☐ Docker и Docker Compose установлены
- ☐ Проект склонирован
- ☐ Все предыдущие контейнеры остановлены
- ☐ Порт 8000 свободен

### Test Execution
- ☐ Server Setup & Health (TC-SH-001 до TC-SH-003)
- ☐ Endpoint Enrollment (TC-EN-001 до TC-EN-003)
- ☐ Policy Management (TC-POL-001 до TC-POL-006)
- ☐ Agent Operations (TC-AG-001 до TC-AG-003)
- ☐ End-to-End Scenarios (TC-E2E-001 до TC-E2E-002)
- ☐ Negative Testing (TC-NEG-001 до TC-NEG-003)
- ☐ Database & Persistence (TC-DB-001 до TC-DB-002)
- ☐ Monitoring & Observability (TC-MON-001 до TC-MON-002)

### Post-test Cleanup
- ☐ Остановить контейнеры: `make stop`
- ☐ Очистить данные: `make clean` (опционально)
- ☐ Сохранить скриншоты/логи при failures

---

## Приложение B: Bug Report Template

```markdown
### Bug ID: BUG-XXXX

**Title**: [Component] Short description

**Severity**: ☐ Critical ☐ High ☐ Medium ☐ Low

**Test Case**: TC-XXX-XXX

**Environment**:
- OS:
- Docker version:
- Branch/Commit:

**Steps to Reproduce**:
1. Step 1
2. Step 2
3. Step 3

**Expected Result**:


**Actual Result**:


**Logs/Screenshots**:


**Additional Info**:

```

---

## Приложение C: Test Summary Report Template

```
=== UEM Test Lab - Manual Test Execution Report ===

Date: __________
Tester: __________
Build/Version: __________

Test Suite Summary:
- Server Setup & Health:      ___ / 3 passed
- Endpoint Enrollment:         ___ / 3 passed
- Policy Management:           ___ / 6 passed
- Agent Operations:            ___ / 3 passed
- End-to-End Scenarios:        ___ / 2 passed
- Negative Testing:            ___ / 3 passed
- Database & Persistence:      ___ / 2 passed
- Monitoring & Observability:  ___ / 2 passed

Total: ___ / 24 passed (___%)

Critical Issues Found: ___
High Issues Found: ___
Medium Issues Found: ___
Low Issues Found: ___

Comments:



Recommendation: ☐ Ready for Release ☐ Not Ready ☐ Conditional Release
```

---

**Версия документа**: 1.0
**Дата последнего обновления**: 2026-01-08
**Автор**: Senior QA Engineer
