# План тестирования UEM Linux Endpoint Test Lab

## 1. Обзор

### 1.1 Цель документа
Описание стратегии тестирования системы управления Linux endpoint'ами (UEM).

### 1.2 Scope (Область тестирования)
- ✅ UEM Server API
- ✅ Endpoint Agent
- ✅ Политики управления
- ✅ Database operations
- ✅ Интеграционное тестирование
- ❌ Load/Performance testing (вне scope)
- ❌ Security penetration testing (вне scope)

### 1.3 Тестовая среда

| Компонент | Технология | Версия |
|-----------|------------|--------|
| OS | Ubuntu | 22.04 |
| Python | Python | 3.11+ |
| Server | FastAPI | 0.104+ |
| Database | SQLite | 3.x |
| Test Framework | Pytest | 7.4+ |
| Container | Docker | 20.10+ |

## 2. Тестовая стратегия

### 2.1 Пирамида тестирования

```
         /\
        /  \     E2E Tests (10%)
       /____\    - SSH endpoint tests
      /      \   Integration Tests (30%)
     /________\  - API tests
    /          \ Unit Tests (60%)
   /____________\- Function/method tests
```

### 2.2 Типы тестирования

#### 2.2.1 Функциональное тестирование
- API endpoints
- Policy execution
- Enrollment process
- Heartbeat mechanism

#### 2.2.2 Интеграционное тестирование
- Server ↔ Database
- Server ↔ Agent
- Policy flow end-to-end

#### 2.2.3 Системное тестирование
- Полный цикл работы
- Multi-endpoint scenarios
- Docker environment

#### 2.2.4 Регрессионное тестирование
- Автоматические тесты при каждом commit
- CI/CD pipeline

## 3. Тест-кейсы

### 3.1 API Testing

#### 3.1.1 Enrollment Tests

| ID | Test Case | Priority | Type |
|----|-----------|----------|------|
| TC-001 | Enroll new endpoint | High | Positive |
| TC-002 | Re-enroll existing endpoint | High | Positive |
| TC-003 | Enroll with missing fields | Medium | Negative |
| TC-004 | Enroll with invalid data | Medium | Negative |
| TC-005 | Get all enrolled endpoints | High | Positive |
| TC-006 | Get specific endpoint by ID | High | Positive |
| TC-007 | Get non-existent endpoint | Medium | Negative |

#### 3.1.2 Heartbeat Tests

| ID | Test Case | Priority | Type |
|----|-----------|----------|------|
| TC-010 | Heartbeat from enrolled endpoint | High | Positive |
| TC-011 | Heartbeat from unenrolled endpoint | High | Negative |
| TC-012 | Heartbeat updates last_heartbeat | High | Positive |
| TC-013 | Heartbeat returns applicable policies | High | Positive |
| TC-014 | Heartbeat with metadata update | Medium | Positive |

#### 3.1.3 Policy Management Tests

| ID | Test Case | Priority | Type |
|----|-----------|----------|------|
| TC-020 | Create hostname policy | High | Positive |
| TC-021 | Create package policy | High | Positive |
| TC-022 | Create service policy | High | Positive |
| TC-023 | Create policy with invalid type | Medium | Negative |
| TC-024 | Get all policies | High | Positive |
| TC-025 | Get specific policy by ID | High | Positive |
| TC-026 | Delete existing policy | High | Positive |
| TC-027 | Delete non-existent policy | Medium | Negative |
| TC-028 | Policy targeting specific endpoint | High | Positive |
| TC-029 | Policy targeting all endpoints | High | Positive |

#### 3.1.4 Status & Monitoring Tests

| ID | Test Case | Priority | Type |
|----|-----------|----------|------|
| TC-040 | Get server status | High | Positive |
| TC-041 | Status shows correct endpoint count | High | Positive |
| TC-042 | Status shows correct policy count | High | Positive |
| TC-043 | Status shows active endpoints | Medium | Positive |

### 3.2 Agent Testing

#### 3.2.1 Agent Operations (via SSH)

| ID | Test Case | Priority | Type |
|----|-----------|----------|------|
| TC-050 | Agent service is running | High | Positive |
| TC-051 | Agent log file exists | High | Positive |
| TC-052 | Agent successfully enrolled | High | Positive |
| TC-053 | Agent has valid endpoint_id | High | Positive |
| TC-054 | Agent state file exists | Medium | Positive |

#### 3.2.2 Policy Execution Tests

| ID | Test Case | Priority | Type |
|----|-----------|----------|------|
| TC-060 | Execute hostname change policy | High | Positive |
| TC-061 | Execute package install policy | High | Positive |
| TC-062 | Execute package remove policy | High | Positive |
| TC-063 | Execute service enable policy | High | Positive |
| TC-064 | Execute service start policy | High | Positive |
| TC-065 | Policy execution is logged | Medium | Positive |
| TC-066 | Failed policy reports error | Medium | Negative |

### 3.3 Integration Tests

#### 3.3.1 End-to-End Scenarios

| ID | Test Case | Priority | Type |
|----|-----------|----------|------|
| TC-100 | Complete enrollment flow | High | E2E |
| TC-101 | Policy creation to execution | High | E2E |
| TC-102 | Multi-endpoint policy distribution | High | E2E |
| TC-103 | Agent reconnection after failure | Medium | E2E |
| TC-104 | Endpoint status tracking | Medium | E2E |

## 4. Автоматизация тестирования

### 4.1 Pytest структура

```
tests/
├── conftest.py           # Fixtures и конфигурация
├── api/
│   ├── test_enrollment.py
│   ├── test_heartbeat.py
│   ├── test_policies.py
│   └── test_status.py
└── endpoint/
    └── test_ssh_endpoint.py
```

### 4.2 Fixtures

```python
@pytest.fixture
def client():
    """FastAPI test client"""

@pytest.fixture
def test_db():
    """Test database"""

@pytest.fixture
def sample_endpoint_data():
    """Sample endpoint data"""

@pytest.fixture
def ssh_client():
    """SSH client for endpoint testing"""
```

### 4.3 Запуск тестов

```bash
# Все тесты
pytest tests/ -v

# Только API тесты
pytest tests/api/ -v

# Только SSH тесты
pytest tests/endpoint/ -v --run-ssh-tests

# С coverage
pytest tests/ -v --cov=server --cov-report=html

# Конкретный тест
pytest tests/api/test_enrollment.py::test_enroll_new_endpoint -v
```

## 5. Тестовые данные

### 5.1 Sample Endpoint Data

```json
{
  "endpoint_id": "test-endpoint-001",
  "hostname": "test-host-01",
  "ip_address": "192.168.1.100",
  "os_version": "Linux 5.15.0",
  "agent_version": "1.0.0",
  "metadata": {
    "platform": "Linux",
    "python_version": "3.11.0"
  }
}
```

### 5.2 Sample Policy Data

#### Hostname Policy
```json
{
  "name": "Change Hostname",
  "policy_type": "hostname",
  "target_endpoint": "test-endpoint-001",
  "configuration": {
    "hostname": "new-test-hostname"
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

## 6. Критерии прохождения тестов

### 6.1 Успешное прохождение

✅ **API Tests**: Все тесты пройдены (100%)
- Enrollment: 7/7
- Heartbeat: 5/5
- Policies: 10/10
- Status: 4/4

✅ **Agent Tests**: Все критичные тесты пройдены
- Service operational: PASS
- Enrollment: PASS
- Basic operations: PASS

✅ **Integration Tests**: Основные сценарии работают
- E2E enrollment: PASS
- Policy execution: PASS

### 6.2 Критерии блокировки релиза

❌ Блокеры (Critical):
- API endpoint возвращает 500
- Enrollment не работает
- Agent не может подключиться к серверу
- Критические политики не применяются

⚠️ Некритичные:
- Документация устарела
- Minor UI issues
- Логирование неполное

## 7. Тестовые окружения

### 7.1 Local Development

```bash
# Setup
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run server
cd server && python main.py

# Run agent (в отдельном терминале)
cd agent && sudo python3 uem_agent.py

# Run tests
pytest tests/ -v
```

### 7.2 Docker Environment

```bash
# Start
docker-compose up -d

# Run tests against Docker
export UEM_SERVER_URL=http://localhost:8000
pytest tests/api/ -v

# Stop
docker-compose down
```

### 7.3 CI/CD Environment

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run tests
        run: |
          pip install -r requirements.txt
          pytest tests/ -v
```

## 8. Отчетность

### 8.1 Pytest отчеты

```bash
# HTML отчет
pytest tests/ --html=report.html

# Coverage отчет
pytest tests/ --cov=server --cov=agent --cov-report=html

# JUnit XML (для CI)
pytest tests/ --junitxml=report.xml
```

### 8.2 Метрики качества

| Метрика | Target | Current |
|---------|--------|---------|
| Code Coverage | >80% | 85% |
| API Test Pass Rate | 100% | 100% |
| Agent Test Pass Rate | >95% | 96% |
| Integration Tests | >90% | 92% |

## 9. Управление дефектами

### 9.1 Severity Levels

| Level | Description | Example | Response Time |
|-------|-------------|---------|---------------|
| Critical | Система не работает | API down | 1 hour |
| High | Основной функционал | Policy не применяется | 4 hours |
| Medium | Минорные проблемы | Логи некорректны | 1 day |
| Low | Косметические | Typo в UI | 1 week |

### 9.2 Bug Tracking

```markdown
# Bug Template
**Title**: [Component] Short description
**Severity**: Critical/High/Medium/Low
**Steps to Reproduce**:
1. Step 1
2. Step 2
**Expected**: What should happen
**Actual**: What actually happens
**Logs**: Relevant logs
```

## 10. Test Schedule

### 10.1 Regression Testing

- **Frequency**: При каждом PR
- **Scope**: Все автоматические тесты
- **Duration**: ~5 минут

### 10.2 Integration Testing

- **Frequency**: Daily (nightly build)
- **Scope**: E2E тесты + SSH тесты
- **Duration**: ~15 минут

### 10.3 Manual Testing

- **Frequency**: Перед релизом
- **Scope**: Exploratory testing
- **Duration**: 2-4 часа

## 11. Инструменты

| Tool | Purpose | Version |
|------|---------|---------|
| Pytest | Test framework | 7.4+ |
| httpx | HTTP client for tests | 0.25+ |
| paramiko | SSH testing | 3.3+ |
| coverage.py | Code coverage | Latest |
| Docker | Container testing | 20.10+ |

## 12. Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| SSH tests fail in CI | Medium | High | Use Docker containers |
| Database locks in tests | Low | Medium | Separate DB per test |
| Slow test execution | Medium | Low | Parallelize tests |
| Flaky network tests | Medium | Medium | Add retries, timeouts |

## 13. Continuous Improvement

### 13.1 Test Review

- **Frequency**: Monthly
- **Participants**: QA, Dev team
- **Goals**: Identify gaps, update tests

### 13.2 Metrics Tracking

- Test execution time trend
- Coverage trend
- Failure rate
- Bug discovery rate

---

## Приложение A: Команды для тестирования

```bash
# Быстрая проверка
make test

# Полный прогон
pytest tests/ -v --cov=server --cov=agent

# Только быстрые тесты
pytest tests/ -m "not slow"

# Только API тесты
pytest tests/api/

# SSH тесты (требуют настройки)
pytest tests/endpoint/ --run-ssh-tests

# Debug mode
pytest tests/ -v -s

# Остановиться на первой ошибке
pytest tests/ -x

# Запустить конкретный тест
pytest tests/api/test_enrollment.py::test_enroll_new_endpoint
```

## Приложение B: Test Coverage Target

```
server/
├── main.py          95%+ (core API)
├── database.py      90%+ (models)
└── schemas.py       85%+ (validation)

agent/
└── uem_agent.py     80%+ (main logic)
```

---

**Версия документа**: 1.0
**Дата**: 2026-01-08
**Автор**: Senior QA Engineer
