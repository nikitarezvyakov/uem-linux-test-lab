# UEM Linux Endpoint Test Lab

> **Unified Endpoint Management (UEM) Test Lab** - тестовый стенд для ручного и автоматизированного тестирования Linux endpoint'ов в системе UEM/MDM.

![Architecture](https://img.shields.io/badge/Architecture-Microservices-blue)
![Python](https://img.shields.io/badge/Python-3.11-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-orange)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)
![Tests](https://img.shields.io/badge/Tests-Pytest-red)

## 📋 Содержание

- [Описание](#описание)
- [Архитектура](#архитектура)
- [Быстрый старт](#быстрый-старт)
- [Компоненты проекта](#компоненты-проекта)
- [Тестирование](#тестирование)
- [Документация](#документация)
- [Примеры использования](#примеры-использования)

---

## 🎯 Описание

**UEM Linux Endpoint Test Lab** - это полнофункциональный тестовый стенд для разработки и тестирования систем управления Linux endpoint'ами. Проект включает:

- ✅ **UEM Server** (FastAPI) - центральный сервер управления
- ✅ **Linux Agent** - агент для endpoint'ов с поддержкой systemd
- ✅ **REST API** - полный набор API для управления
- ✅ **Policy Engine** - система политик (hostname, package, service)
- ✅ **Automated Tests** - автотесты на Pytest
- ✅ **Docker Support** - готовая Docker-инфраструктура
- ✅ **Ansible Playbooks** - автоматизация развертывания

## 🏗️ Архитектура

```
┌─────────────────────────────────────────────────────┐
│                    UEM Server                       │
│              (FastAPI + SQLite)                     │
│                                                     │
│  ┌───────────┐  ┌──────────┐  ┌──────────────┐   │
│  │   REST    │  │ Policy   │  │   Database   │   │
│  │    API    │  │  Engine  │  │   (SQLite)   │   │
│  └───────────┘  └──────────┘  └──────────────┘   │
└─────────────────────────────────────────────────────┘
                         │
          ┌──────────────┼──────────────┐
          │              │              │
    ┌─────▼─────┐  ┌─────▼─────┐  ┌────▼──────┐
    │ Endpoint 1│  │ Endpoint 2│  │ Endpoint 3│
    │           │  │           │  │           │
    │   Agent   │  │   Agent   │  │   Agent   │
    │ (systemd) │  │ (systemd) │  │ (systemd) │
    └───────────┘  └───────────┘  └───────────┘
```

### Структура проекта

```
uem-test-lab/
├── server/              # UEM Server (FastAPI)
│   ├── main.py         # Основное приложение
│   ├── database.py     # Модели БД
│   ├── schemas.py      # Pydantic схемы
│   └── Dockerfile      # Docker образ сервера
│
├── agent/              # Linux Endpoint Agent
│   ├── uem_agent.py    # Агент endpoint
│   ├── install.sh      # Установочный скрипт
│   ├── uem-agent.service   # systemd service
│   └── Dockerfile      # Docker образ endpoint
│
├── tests/              # Автоматические тесты
│   ├── api/           # API тесты
│   │   ├── test_enrollment.py
│   │   ├── test_heartbeat.py
│   │   ├── test_policies.py
│   │   └── test_status.py
│   ├── endpoint/      # Endpoint тесты
│   │   └── test_ssh_endpoint.py
│   └── conftest.py    # Pytest fixtures
│
├── ansible/            # Ansible playbooks
│   ├── inventory.ini
│   ├── setup-server.yml
│   ├── setup-endpoints.yml
│   └── playbook.yml
│
├── docs/               # Документация
│   ├── ARCHITECTURE.md
│   ├── TEST_PLAN.md
│   └── MANUAL_TESTS.md
│
├── docker-compose.yml  # Docker Compose
├── Makefile           # Утилиты для управления
├── requirements.txt   # Python зависимости
└── README.md          # Этот файл
```

## 🚀 Быстрый старт

### Вариант 1: Docker Compose (Рекомендуется)

```bash
# 1. Клонировать репозиторий
git clone <repository-url>
cd uem-test-lab

# 2. Запустить стенд
make start

# 3. Проверить статус
make status

# 4. Открыть в браузере
# Server UI: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Вариант 2: Локальная установка

```bash
# 1. Установить зависимости
make install-deps

# 2. Запустить сервер
cd server
python main.py

# 3. В другом терминале - запустить агент
cd agent
sudo python3 uem_agent.py
```

### Вариант 3: Ansible (для production-like окружения)

```bash
# 1. Настроить inventory
vim ansible/inventory.ini

# 2. Развернуть сервер
ansible-playbook -i ansible/inventory.ini ansible/setup-server.yml

# 3. Развернуть endpoints
ansible-playbook -i ansible/inventory.ini ansible/setup-endpoints.yml
```

## 📦 Компоненты проекта

### 1. UEM Server

**Стек**: FastAPI, SQLAlchemy, SQLite

**Основные endpoints**:

| Метод | Endpoint | Описание |
|-------|----------|----------|
| POST | `/enroll` | Регистрация endpoint |
| POST | `/heartbeat` | Heartbeat от endpoint |
| GET | `/endpoints` | Список всех endpoints |
| GET | `/endpoints/{id}` | Информация о конкретном endpoint |
| POST | `/policies` | Создание политики |
| GET | `/policies` | Список политик |
| DELETE | `/policies/{id}` | Удаление политики |
| GET | `/status` | Статус сервера |

**Запуск**:
```bash
cd server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Linux Agent

**Функции**:
- Автоматическая регистрация на сервере
- Периодический heartbeat
- Выполнение политик
- Логирование в `/var/log/uem-agent.log`

**Установка**:
```bash
cd agent
sudo bash install.sh
```

**Управление**:
```bash
# Статус
sudo systemctl status uem-agent

# Логи
sudo journalctl -u uem-agent -f
tail -f /var/log/uem-agent.log
```

### 3. Политики (Policies)

#### Hostname Policy
```json
{
  "name": "Change Hostname",
  "policy_type": "hostname",
  "target_endpoint": "endpoint-id",
  "configuration": {
    "hostname": "new-hostname"
  }
}
```

#### Package Policy
```json
{
  "name": "Install Nginx",
  "policy_type": "package",
  "configuration": {
    "action": "install",
    "package": "nginx"
  }
}
```

#### Service Policy
```json
{
  "name": "Enable SSH",
  "policy_type": "service",
  "configuration": {
    "action": "enable",
    "service": "ssh"
  }
}
```

## 🧪 Тестирование

### Запуск тестов

```bash
# Все тесты
make test

# Только API тесты
make test-api

# Только SSH endpoint тесты
make test-ssh
```

### Структура тестов

```python
tests/
├── api/
│   ├── test_enrollment.py    # Тесты регистрации
│   ├── test_heartbeat.py     # Тесты heartbeat
│   ├── test_policies.py      # Тесты политик
│   └── test_status.py        # Тесты статуса
└── endpoint/
    └── test_ssh_endpoint.py  # Тесты через SSH
```

### Пример теста

```python
def test_enroll_endpoint(client, sample_endpoint_data):
    """Test enrolling a new endpoint."""
    response = client.post("/enroll", json=sample_endpoint_data)

    assert response.status_code == 200
    assert response.json()["success"] is True
```

## 📖 Документация

Подробная документация находится в папке [docs/](docs/):

- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - Архитектура системы
- **[TEST_PLAN.md](docs/TEST_PLAN.md)** - План тестирования
- **[MANUAL_TESTS.md](docs/MANUAL_TESTS.md)** - Ручные тест-кейсы

## 💡 Примеры использования

### 1. Регистрация endpoint через API

```bash
curl -X POST http://localhost:8000/enroll \
  -H "Content-Type: application/json" \
  -d '{
    "endpoint_id": "test-001",
    "hostname": "test-host",
    "ip_address": "192.168.1.100",
    "os_version": "Ubuntu 22.04",
    "agent_version": "1.0.0"
  }'
```

### 2. Создание политики

```bash
curl -X POST http://localhost:8000/policies \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Install Nginx",
    "policy_type": "package",
    "configuration": {
      "action": "install",
      "package": "nginx"
    }
  }'
```

### 3. Просмотр всех endpoints

```bash
curl http://localhost:8000/endpoints | jq
```

### 4. Проверка статуса сервера

```bash
curl http://localhost:8000/status | jq
```

## 🛠️ Полезные команды

```bash
# Makefile команды
make help          # Список всех команд
make start         # Запуск стенда
make stop          # Остановка
make logs          # Просмотр логов
make clean         # Очистка
make test          # Запуск тестов
make status        # Статус сервера

# Docker команды
docker-compose ps                    # Статус контейнеров
docker-compose logs -f uem-server    # Логи сервера
docker-compose logs -f endpoint-1    # Логи endpoint
docker-compose exec uem-server bash  # Shell в сервере
docker-compose exec endpoint-1 bash  # Shell в endpoint

# Просмотр БД
sqlite3 server/uem_server.db ".tables"
sqlite3 server/uem_server.db "SELECT * FROM endpoints;"
```

## 🔧 Конфигурация

### Переменные окружения

**Server**:
- Нет дополнительных переменных (использует SQLite по умолчанию)

**Agent**:
- `UEM_SERVER_URL` - URL сервера (default: `http://localhost:8000`)
- `HEARTBEAT_INTERVAL` - интервал heartbeat в секундах (default: `60`)

### Настройка Docker Compose

Отредактируйте [docker-compose.yml](docker-compose.yml) для изменения:
- Количества endpoints
- Портов
- Переменных окружения

## 📊 Мониторинг

### Логи сервера
```bash
# Docker
docker-compose logs -f uem-server

# Локально
tail -f server/logs/uem-server.log
```

### Логи агента
```bash
# Docker
docker-compose logs -f endpoint-1

# Локально
sudo tail -f /var/log/uem-agent.log
sudo journalctl -u uem-agent -f
```

### База данных
```bash
# Просмотр endpoints
sqlite3 server/uem_server.db "SELECT endpoint_id, hostname, status FROM endpoints;"

# Просмотр политик
sqlite3 server/uem_server.db "SELECT name, policy_type, status FROM policies;"
```

## 🤝 Разработка

### Добавление новой политики

1. Добавить тип в [server/main.py](server/main.py):
```python
valid_types = ["hostname", "package", "service", "your_new_type"]
```

2. Реализовать обработчик в [agent/uem_agent.py](agent/uem_agent.py):
```python
def _execute_your_new_type_policy(self, config):
    # Ваша логика
    pass
```

3. Добавить тесты в [tests/api/test_policies.py](tests/api/test_policies.py)

### Структура базы данных

```sql
endpoints:
  - id, endpoint_id, hostname, ip_address
  - os_version, agent_version, status
  - enrolled_at, last_heartbeat, metadata

policies:
  - id, policy_id, name, policy_type
  - target_endpoint, configuration, status
  - created_at, updated_at

policy_executions:
  - id, endpoint_id, policy_id
  - status, result, executed_at
```

## ❓ Troubleshooting

### Проблема: Agent не может подключиться к серверу

**Решение**:
```bash
# Проверить доступность сервера
curl http://localhost:8000/status

# Проверить логи агента
sudo tail -f /var/log/uem-agent.log

# Проверить переменную окружения
echo $UEM_SERVER_URL
```

### Проблема: Политики не применяются

**Решение**:
```bash
# Проверить, что агент получает политики
sudo grep "policies to execute" /var/log/uem-agent.log

# Проверить права sudo для агента
sudo visudo
# Добавить: root ALL=(ALL) NOPASSWD: ALL
```

### Проблема: Docker контейнеры не запускаются

**Решение**:
```bash
# Пересобрать образы
docker-compose build --no-cache

# Очистить и запустить заново
make clean
make start
```

## 📝 License

Этот проект создан в образовательных целях для тестирования систем UEM/MDM.

## 🙏 Автор

 QA / DevOps Engineer Никита Резвяков

---

**Полезные ссылки**:
- Server UI: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Alternative API docs: http://localhost:8000/redoc
