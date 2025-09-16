# WebSocket Server

A **production-ready WebSocket server** built with [FastAPI](https://fastapi.tiangolo.com/) and [Python WebSockets](https://websockets.readthedocs.io/).  
This project implements a scalable **channel-based messaging system** with **Redis integration**, **token-based authentication**, **structured logging**, and **comprehensive unit tests**.  

---

## 🚀 Features

- ⚡ **FastAPI-based WebSocket server** with async-first design  
- 🔑 **Authentication** using token-based security  
- 📡 **Channel system** (join, leave, broadcast)  
- 🗄️ **Redis integration** for state management and pub/sub  
- 📝 **Advanced logging** (JSON logs, custom filters & formatters)  
- 🚨 **Custom exception handling** with unified responses  
- 🧪 **Unit tests** with `pytest` for all core modules  
- ⚙️ **Configurable via `config.py` and JSON logging config**  

---

## 📂 Project Structure

```
## 📂 Project Structure

websocket-server/
├── pytest.ini                   # Pytest configuration
├── requirements.txt             # Dependencies
├── src
│   ├── auth                     # Authentication layer
│   │   ├── auth_service.py
│   │   └── token_schema.py
│   ├── config.py                # Centralized settings
│   ├── custom_exceptions        # Exception hierarchy
│   │   └── exceptions.py
│   ├── custom_logger            # Logging system
│   │   ├── config.py
│   │   ├── filters.py
│   │   ├── formatters.py
│   │   ├── handlers.py
│   │   ├── __init__.py
│   │   ├── logger_manager.py
│   │   └── logging_config.json
│   ├── helper                   # Utility functions
│   │   └── utils.py
│   ├── main.py                  # FastAPI entry point
│   ├── redis_manager            # Redis client wrapper
│   │   └── redis_client.py
│   ├── tests                    # Unit tests
│   │   ├── conftest.py
│   │   ├── __init__.py
│   │   ├── test_auth_service.py
│   │   ├── test_connection_manager.py
│   │   ├── test_logger.py
│   │   ├── test_main.py
│   │   ├── test_redis_manager.py
│   │   ├── test_router_ws.py
│   │   └── test_token_schema.py
│   ├── web_socket               # Core WebSocket logic
│   │   ├── connection_manager.py
│   │   └── publisher_schema.py
│   └── ws_channels              # WebSocket channel routing
│       └── router.py
   docs/webserver-documentation


```

---

## ⚡ Installation

### 1. Clone the repository
```bash
git clone https://github.com/Umar-Din/websocket-server.git
cd websocket-server
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate   # On Linux/Mac
venv\Scripts\activate      # On Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Redis
Make sure you have Redis installed and running locally or remotely.  
For local installation:
```bash
# Linux / Mac (with Homebrew)
brew install redis
redis-server
```
### 4. setup .env from .env-sample
## !Important



Or using Docker:
```bash
docker run -d -p 6379:6379 redis
```

---

## ▶️ Running the Server

Run the server using **Uvicorn**:
```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🔑 Authentication

Clients must connect with a **valid token**. Example WebSocket connection request:

```javascript
const ws = new WebSocket("ws://localhost:8000/ws?token=YOUR_TOKEN");
```

If the token is invalid, the connection will be rejected.

---

## 📡 Channel System

- **Join a channel**
- **Leave a channel**
- **Broadcast messages** to all clients in a channel

Example WebSocket message format: consider documentation
```

---

## 🧪 Running Tests

Tests are written using `pytest`. To run:
```bash
pytest -v
```

---

## 📝 Logging

The server uses **structured JSON logging**.  
You can customize logging via `src/logging_config.json`.  

Example log entry:
```json
{
  "timestamp": "2025-09-16T12:00:00Z",
  "level": "INFO",
  "message": "Client joined channel",
  "channel": "news",
  "client_id": "abc123"
}
```

---

## ⚙️ Configuration

All configuration values (e.g., Redis URL, log level, etc.) can be set in:
- `src/config.py`  
- `src/logging_config.json`

Environment variables are supported for overriding defaults.

---

## 📌 Roadmap

- [ ] Add support for horizontal scaling with multiple workers  
- [ ] Implement message persistence  
- [ ] Add rate limiting per channel  
- [ ] Improve monitoring & metrics (Prometheus/Grafana)  

---

## 🤝 Contributing

Contributions are welcome!  
Please fork the repository, create a feature branch, and submit a pull request.

---
