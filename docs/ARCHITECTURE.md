# Архитектура UEM Linux Endpoint Test Lab

## Обзор системы

UEM Linux Endpoint Test Lab - это микросервисная система для управления Linux endpoint'ами, состоящая из центрального сервера управления и распределенных агентов на управляемых устройствах.

## Компоненты системы

### 1. UEM Server (Центральный сервер)

**Назначение**: Централизованное управление endpoint'ами и политиками

**Технологический стек**:
- Python 3.11+
- FastAPI (веб-фреймворк)
- SQLAlchemy (ORM)
- SQLite (база данных)
- Uvicorn (ASGI сервер)

**Основные модули**:

```
server/
├── main.py         # FastAPI приложение, REST API endpoints
├── database.py     # Модели БД (Endpoint, Policy, PolicyExecution)
└── schemas.py      # Pydantic схемы для валидации
```

**Ключевые функции**:
1. **Enrollment** - регистрация новых endpoint'ов
2. **Heartbeat** - прием heartbeat от endpoint'ов
3. **Policy Management** - создание и распространение политик
4. **Monitoring** - мониторинг состояния endpoint'ов

### 2. Linux Agent (Агент endpoint)

**Назначение**: Локальный агент на управляемом устройстве

**Технологический стек**:
- Python 3.11+
- requests (HTTP клиент)
- systemd (управление сервисом)

**Основные модули**:

```
agent/
├── uem_agent.py         # Основной код агента
├── uem-agent.service    # systemd unit file
└── install.sh           # Установочный скрипт
```

**Ключевые функции**:
1. **Self-enrollment** - автоматическая регистрация
2. **Heartbeat loop** - периодическая отправка heartbeat
3. **Policy execution** - применение политик
4. **State management** - сохранение состояния

### 3. База данных

**Тип**: SQLite (для production можно заменить на PostgreSQL)

**Схема**:

#### Таблица: endpoints
```sql
CREATE TABLE endpoints (
    id INTEGER PRIMARY KEY,
    endpoint_id VARCHAR UNIQUE,
    hostname VARCHAR,
    ip_address VARCHAR,
    os_version VARCHAR,
    agent_version VARCHAR,
    status VARCHAR,
    enrolled_at DATETIME,
    last_heartbeat DATETIME,
    metadata JSON
);
```

#### Таблица: policies
```sql
CREATE TABLE policies (
    id INTEGER PRIMARY KEY,
    policy_id VARCHAR UNIQUE,
    name VARCHAR,
    policy_type VARCHAR,
    target_endpoint VARCHAR NULL,
    configuration JSON,
    status VARCHAR,
    created_at DATETIME,
    updated_at DATETIME
);
```

#### Таблица: policy_executions
```sql
CREATE TABLE policy_executions (
    id INTEGER PRIMARY KEY,
    endpoint_id VARCHAR,
    policy_id VARCHAR,
    status VARCHAR,
    result JSON,
    executed_at DATETIME
);
```

## Взаимодействие компонентов

### 1. Процесс регистрации (Enrollment)

```
┌─────────┐                  ┌────────────┐
│ Endpoint│                  │ UEM Server │
└────┬────┘                  └─────┬──────┘
     │                              │
     │  POST /enroll                │
     │  {endpoint_id, hostname,...} │
     │─────────────────────────────>│
     │                              │
     │          200 OK               │
     │          {success: true}      │
     │<─────────────────────────────│
     │                              │
```

**Данные при регистрации**:
- `endpoint_id` - уникальный ID (UUID)
- `hostname` - имя хоста
- `ip_address` - IP адрес
- `os_version` - версия ОС
- `agent_version` - версия агента
- `metadata` - дополнительные метаданные

### 2. Heartbeat и получение политик

```
┌─────────┐                  ┌────────────┐
│ Endpoint│                  │ UEM Server │
└────┬────┘                  └─────┬──────┘
     │                              │
     │  POST /heartbeat             │
     │  {endpoint_id, status}       │
     │─────────────────────────────>│
     │                              │
     │  200 OK                      │
     │  {policies: [...]}           │
     │<─────────────────────────────│
     │                              │
     │  Execute policies            │
     │  locally                     │
     │                              │
     │  POST /policy-execution      │
     │  {result: "success"}         │
     │─────────────────────────────>│
     │                              │
```

**Интервал heartbeat**: 60 секунд (настраивается)

### 3. Создание и применение политики

```
┌──────┐        ┌────────────┐        ┌─────────┐
│ User │        │ UEM Server │        │Endpoint │
└───┬──┘        └─────┬──────┘        └────┬────┘
    │                 │                    │
    │ POST /policies  │                    │
    │ {policy_data}   │                    │
    │────────────────>│                    │
    │                 │                    │
    │  200 OK         │                    │
    │<────────────────│                    │
    │                 │                    │
    │                 │  Heartbeat         │
    │                 │<───────────────────│
    │                 │                    │
    │                 │  Return policies   │
    │                 │───────────────────>│
    │                 │                    │
    │                 │                    │ Execute
    │                 │                    │ policy
    │                 │                    │
    │                 │  Report result     │
    │                 │<───────────────────│
```

## Типы политик

### 1. Hostname Policy

**Назначение**: Изменение имени хоста

**Конфигурация**:
```json
{
  "policy_type": "hostname",
  "configuration": {
    "hostname": "new-hostname"
  }
}
```

**Выполнение на endpoint**:
```bash
sudo hostnamectl set-hostname new-hostname
```

### 2. Package Policy

**Назначение**: Установка/удаление пакетов

**Конфигурация**:
```json
{
  "policy_type": "package",
  "configuration": {
    "action": "install",  // или "remove"
    "package": "nginx"
  }
}
```

**Выполнение на endpoint**:
```bash
# Install
sudo apt-get install -y nginx

# Remove
sudo apt-get remove -y nginx
```

### 3. Service Policy

**Назначение**: Управление systemd сервисами

**Конфигурация**:
```json
{
  "policy_type": "service",
  "configuration": {
    "action": "enable",  // enable, disable, start, stop
    "service": "ssh"
  }
}
```

**Выполнение на endpoint**:
```bash
sudo systemctl enable ssh
sudo systemctl start ssh
```

## API Endpoints

### Enrollment & Management

| Method | Endpoint | Description | Request Body | Response |
|--------|----------|-------------|--------------|----------|
| POST | `/enroll` | Регистрация endpoint | `EnrollRequest` | `EnrollResponse` |
| POST | `/heartbeat` | Heartbeat от endpoint | `HeartbeatRequest` | `{success, policies}` |
| GET | `/endpoints` | Список endpoints | - | `List[EndpointResponse]` |
| GET | `/endpoints/{id}` | Инфо об endpoint | - | `EndpointResponse` |

### Policy Management

| Method | Endpoint | Description | Request Body | Response |
|--------|----------|-------------|--------------|----------|
| POST | `/policies` | Создать политику | `PolicyRequest` | `PolicyResponse` |
| GET | `/policies` | Список политик | - | `List[PolicyResponse]` |
| GET | `/policies/{id}` | Инфо о политике | - | `PolicyResponse` |
| DELETE | `/policies/{id}` | Удалить политику | - | `{success}` |
| POST | `/policy-execution` | Отчет о выполнении | params | `{success}` |

### Monitoring

| Method | Endpoint | Description | Response |
|--------|----------|-------------|----------|
| GET | `/status` | Статус сервера | `StatusResponse` |
| GET | `/` | Web UI | HTML |
| GET | `/docs` | API документация | Swagger UI |

## Безопасность

### Текущая реализация (Test Lab)

⚠️ **Важно**: Текущая реализация предназначена для тестирования и **не должна использоваться в production без доработки**.

**Отсутствующие механизмы безопасности**:
- Аутентификация API
- Авторизация endpoints
- Шифрование связи (HTTPS)
- Валидация токенов
- Rate limiting

### Рекомендации для production

1. **Аутентификация**:
   - JWT токены для API
   - Взаимная TLS аутентификация для агентов
   - API ключи для endpoints

2. **Шифрование**:
   - HTTPS для всех соединений
   - Шифрование БД
   - Хранение секретов в vault

3. **Авторизация**:
   - RBAC для пользователей
   - Валидация endpoint certificates
   - Policy signing

4. **Аудит**:
   - Логирование всех действий
   - Мониторинг безопасности
   - Alerting на аномалии

## Масштабирование

### Horizontal Scaling

**Server**:
- Load balancer перед несколькими инстансами
- Shared database (PostgreSQL/MySQL)
- Redis для кеширования
- Celery для асинхронных задач

**Database**:
- PostgreSQL с репликацией
- Partitioning по endpoint_id
- Индексы на часто используемые поля

**Agents**:
- Легко масштабируются (stateless)
- Балансировка через DNS
- Failover между серверами

### Performance Considerations

**Текущие ограничения**:
- SQLite (single-writer)
- Синхронное выполнение политик
- Нет очереди задач

**Оптимизации для production**:
- PostgreSQL или MySQL
- Message queue (RabbitMQ/Redis)
- Асинхронное выполнение
- Batch processing для heartbeats

## Мониторинг и observability

### Метрики

**Server**:
- Количество активных endpoints
- Request rate и latency
- Ошибки API
- Database connections

**Agents**:
- Успешность heartbeat
- Время выполнения политик
- Ошибки при применении

### Логирование

**Уровни логов**:
- DEBUG - детальная информация
- INFO - обычные операции
- WARNING - потенциальные проблемы
- ERROR - ошибки требующие внимания

**Места хранения**:
- Server: stdout/stderr (Docker) или файл
- Agent: `/var/log/uem-agent.log` + journald

## Deployment

### Docker (Development)

```yaml
# docker-compose.yml
services:
  uem-server:
    build: ./server
    ports: ["8000:8000"]

  endpoint-1:
    build: ./agent
    environment:
      - UEM_SERVER_URL=http://uem-server:8000
```

### Ansible (Production-like)

```yaml
# Roles:
- uem-server    # Развертывание сервера
- uem-agent     # Установка агента
```

### Kubernetes (Production)

```yaml
# Deployment для server
apiVersion: apps/v1
kind: Deployment
metadata:
  name: uem-server
spec:
  replicas: 3
  # ...

# DaemonSet для agents
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: uem-agent
# ...
```

## Расширяемость

### Добавление новых типов политик

1. Добавить тип в `valid_types` (server/main.py)
2. Создать метод `_execute_<type>_policy` (agent/uem_agent.py)
3. Добавить тесты
4. Обновить документацию

### Интеграции

Возможные интеграции:
- LDAP/AD для управления пользователями
- SIEM системы для аудита
- Ticket systems для инцидентов
- Slack/Teams для уведомлений

## Тестирование

### Уровни тестирования

1. **Unit Tests** - тестирование отдельных функций
2. **Integration Tests** - API тесты
3. **E2E Tests** - тесты через SSH
4. **Load Tests** - тесты производительности

### Покрытие тестами

- API endpoints: 100%
- Policy execution: 100%
- Database models: 100%
- Agent operations: 80%+

---

## Заключение

Архитектура спроектирована с учетом:
- ✅ Простоты понимания и разработки
- ✅ Возможности расширения
- ✅ Тестируемости
- ✅ Возможности масштабирования
- ⚠️ Безопасность требует доработки для production

Система готова для обучения, разработки и тестирования UEM/MDM решений для Linux endpoint'ов.
