# Pomodoro Timer Web Application - アーキテクチャ設計書

## 目次
1. [プロジェクト概要](#プロジェクト概要)
2. [ディレクトリ構成](#ディレクトリ構成)
3. [アーキテクチャ設計](#アーキテクチャ設計)
4. [レイヤー設計](#レイヤー設計)
5. [テスタビリティ](#テスタビリティ)
6. [実装パターン](#実装パターン)

---

## プロジェクト概要

### 目的
Flask + HTML/CSS/JavaScript を用いた Pomodoro タイマー Web アプリケーション

### 主要機能
- ⏱️ タイマー機能（作業25分 / 休憩5分）
- 🎯 タイマーの操作（開始、一時停止、停止）
- 📊 統計情報の追跡（完了セッション数、時間記録）
- 🎨 リアルタイム UI 更新

---

## ディレクトリ構成

```
1.pomodoro/
├── app.py                    # Flask メインアプリケーション
├── config.py                 # 設定ファイル（環境変数対応）
├── requirements.txt          # 依存パッケージ
├── .env                      # 環境設定ファイル
├── pomodoro/
│   ├── __init__.py
│   ├── models.py            # データモデル（Pydantic/dataclass）
│   ├── services/
│   │   ├── __init__.py
│   │   ├── timer_service.py        # タイマーロジック
│   │   └── statistics_service.py   # 統計ロジック
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── base.py                    # 抽象基底クラス
│   │   └── session_repository.py      # セッション永続化
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py        # Flask ルーター
│   └── exceptions.py        # カスタム例外クラス
├── static/
│   ├── css/
│   │   └── style.css        # スタイル
│   └── js/
│       ├── timer.js         # タイマーロジック
│       ├── ui.js            # UI 制御
│       └── api.js           # API 通信
├── templates/
│   ├── base.html            # ベーステンプレート
│   └── index.html           # メインページ
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # pytest フィクスチャ
│   ├── test_timer_service.py
│   ├── test_statistics_service.py
│   ├── test_session_repository.py
│   ├── test_api_routes.py
│   └── mocks/
│       ├── __init__.py
│       └── mock_repository.py
└── README.md
```

---

## アーキテクチャ設計

### 3層アーキテクチャ

```
┌─────────────────────────────────┐
│   Presentation Layer            │
│  (HTML/CSS/JavaScript)          │
│  └─ UI コンポーネント            │
│  └─ イベントハンドリング        │
└──────────────┬──────────────────┘
               │
        ┌──────▼──────┐
        │   REST API  │
        │  (Flask)    │
        └──────┬──────┘
               │
┌──────────────▼────────────────────┐
│   Application Layer               │
│  (Service + Repository)           │
│  └─ TimerService                  │
│  └─ StatisticsService             │
│  └─ SessionRepository             │
└──────────────┬────────────────────┘
               │
┌──────────────▼────────────────────┐
│   Data Layer                      │
│  (Database)                       │
│  └─ SQLite / PostgreSQL           │
└─────────────────────────────────┘
```

---

## レイヤー設計

### 1. Presentation Layer（フロントエンド）

**ファイル：** `templates/`, `static/`

**責務：**
- ユーザーインターフェース表示
- ユーザー入力の収集
- リアルタイムなUI更新

**主要コンポーネント：**

```javascript
// static/js/timer.js
class PomodoroTimer {
  constructor() {
    this.timeRemaining = 1500; // 25分
    this.isRunning = false;
  }

  start() { /* ... */ }
  pause() { /* ... */ }
  stop() { /* ... */ }
}

// static/js/api.js
async function startTimer(userId, duration) {
  const response = await fetch('/api/timer/start', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ user_id: userId, duration })
  });
  return response.json();
}
```

---

### 2. API Layer（Flask ルーター）

**ファイル：** `pomodoro/api/routes.py`

**責務：**
- HTTP リクエスト/レスポンス処理
- リクエスト検証
- エラーハンドリング

**主要エンドポイント：**

```python
# GET /api/timer/status
# POST /api/timer/start
# POST /api/timer/pause
# POST /api/timer/stop
# GET /api/statistics
```

**特徴：**
- ビジネスロジックは含まない（薄い層）
- Service への委譲

---

### 3. Business Logic Layer（Services）

**ファイル：** `pomodoro/services/`

**責務：**
- タイマーロジック
- 統計計算
- ビジネスルール適用

#### TimerService

```python
# pomodoro/services/timer_service.py
class TimerService:
    """タイマー管理のビジネスロジック"""
    
    def __init__(self, repository: SessionRepository):
        self.repository = repository
    
    def start_timer(self, user_id: str, duration: int) -> dict:
        """タイマーを開始"""
        if duration <= 0:
            raise ValueError("Duration must be positive")
        return self.repository.create_session(user_id, duration)
    
    def pause_timer(self, session_id: str) -> dict:
        """タイマーを一時停止"""
        session = self.repository.get_session(session_id)
        if not session:
            raise SessionNotFoundError(f"Session {session_id} not found")
        return self.repository.update_session(session_id, {"status": "paused"})
```

#### StatisticsService

```python
# pomodoro/services/statistics_service.py
class StatisticsService:
    """統計情報の計算"""
    
    def __init__(self, repository: SessionRepository):
        self.repository = repository
    
    def get_today_count(self, user_id: str) -> int:
        """本日の完了セッション数"""
        sessions = self.repository.get_user_sessions(user_id, today=True)
        return len([s for s in sessions if s["completed"]])
```

---

### 4. Data Access Layer（Repositories）

**ファイル：** `pomodoro/repositories/`

**責務：**
- データ永続化
- データベース操作の抽象化
- CRUD 操作

#### リポジトリ抽象基底クラス

```python
# pomodoro/repositories/base.py
from abc import ABC, abstractmethod

class SessionRepository(ABC):
    """セッション管理の抽象インターフェース"""
    
    @abstractmethod
    def create_session(self, user_id: str, duration: int) -> dict:
        pass
    
    @abstractmethod
    def get_session(self, session_id: str) -> dict:
        pass
    
    @abstractmethod
    def update_session(self, session_id: str, data: dict) -> dict:
        pass
    
    @abstractmethod
    def get_user_sessions(self, user_id: str, today: bool = False) -> list:
        pass
```

#### 実装例

```python
# pomodoro/repositories/session_repository.py
class SQLiteSessionRepository(SessionRepository):
    """SQLite 実装"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def create_session(self, user_id: str, duration: int) -> dict:
        # SQLite への書き込み
        pass
```

---

### 5. Data Model Layer（モデル）

**ファイル：** `pomodoro/models.py`

**責備：**
- データ構造定義

```python
# pomodoro/models.py
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Session:
    """ポモドーロセッション"""
    id: str
    user_id: str
    type: str  # "work" or "break"
    duration: int  # 秒
    status: str  # "running", "paused", "completed"
    created_at: datetime
    completed_at: Optional[datetime] = None
    
@dataclass
class TimerState:
    """タイマー状態"""
    session_id: str
    time_remaining: int  # 秒
    is_running: bool
```

---

## テスタビリティ

### 設計原則

#### 1. **依存性の注入（DI）**

```python
# ✅ Good - DI を使用
class TimerService:
    def __init__(self, repository: SessionRepository):
        self.repository = repository

# テスト時
mock_repo = MockSessionRepository()
service = TimerService(mock_repo)
```

```python
# ❌ Bad - 直接依存
class TimerService:
    def __init__(self):
        self.db = Database()  # テストしにくい
```

#### 2. **インターフェース分離**

抽象基底クラスで契約を定義し、実装に依存しない

```python
from abc import ABC, abstractmethod

class SessionRepository(ABC):
    @abstractmethod
    def create_session(self, user_id: str, duration: int) -> dict:
        pass
```

#### 3. **ビジネスロジックの分離**

Flask ルーターからビジネスロジックを分離

```python
# API ルーター（薄い層）
@app.route('/api/timer/start', methods=['POST'])
def start_timer():
    service = get_timer_service()  # DI コンテナから取得
    result = service.start_timer(user_id, duration)
    return jsonify(result)

# Service（テスト対象）
def test_timer_service_start():
    service = TimerService(MockRepository())
    result = service.start_timer("user1", 1500)
    assert result["duration"] == 1500
```

---

### テスト構成

#### 単体テスト（Unit Tests）

**対象：** Service, Repository

```python
# tests/test_timer_service.py
import pytest
from pomodoro.services.timer_service import TimerService
from tests.mocks.mock_repository import MockSessionRepository

@pytest.fixture
def timer_service():
    return TimerService(MockSessionRepository())

def test_start_timer_success(timer_service):
    """タイマー開始成功"""
    result = timer_service.start_timer("user1", 1500)
    assert result["duration"] == 1500

def test_start_timer_invalid_duration(timer_service):
    """無効な duration でエラー"""
    with pytest.raises(ValueError):
        timer_service.start_timer("user1", -100)
```

#### 統合テスト（Integration Tests）

**対象：** API ルーター + Service + Repository

```python
# tests/test_api_routes.py
@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c

def test_api_start_timer(client):
    """API: POST /api/timer/start"""
    response = client.post('/api/timer/start',
                          json={"user_id": "user1", "duration": 1500})
    assert response.status_code == 201
    assert response.json["duration"] == 1500
```

#### モック実装

```python
# tests/mocks/mock_repository.py
from pomodoro.repositories.base import SessionRepository

class MockSessionRepository(SessionRepository):
    def __init__(self):
        self.sessions = {}
    
    def create_session(self, user_id: str, duration: int) -> dict:
        session = {
            "id": str(len(self.sessions)),
            "user_id": user_id,
            "duration": duration,
            "status": "running"
        }
        self.sessions[session["id"]] = session
        return session
```

#### pytest フィクスチャ設定

```python
# tests/conftest.py
import pytest
from config import TestConfig
from pomodoro.services.timer_service import TimerService
from tests.mocks.mock_repository import MockSessionRepository

@pytest.fixture
def test_config():
    return TestConfig()

@pytest.fixture
def mock_repository():
    return MockSessionRepository()

@pytest.fixture
def timer_service(mock_repository):
    return TimerService(mock_repository)
```

---

## 実装パターン

### 1. Flask アプリケーション初期化

```python
# app.py
from flask import Flask
from config import Config
from pomodoro.api.routes import create_timer_routes
from pomodoro.services.timer_service import TimerService
from pomodoro.repositories.session_repository import SQLiteSessionRepository

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # リポジトリ初期化
    repository = SQLiteSessionRepository(app.config['DB_PATH'])
    
    # サービス初期化
    timer_service = TimerService(repository)
    
    # ルーター登録
    timer_bp = create_timer_routes(timer_service)
    app.register_blueprint(timer_bp)
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
```

### 2. 設定管理

```python
# config.py
import os
from dataclasses import dataclass

@dataclass
class Config:
    """本番環境設定"""
    WORK_DURATION: int = int(os.getenv("WORK_DURATION", 1500))
    BREAK_DURATION: int = int(os.getenv("BREAK_DURATION", 300))
    DB_PATH: str = os.getenv("DB_PATH", "pomodoro.db")
    ENVIRONMENT: str = "production"

@dataclass
class DevelopmentConfig(Config):
    """開発環境設定"""
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

@dataclass
class TestConfig(Config):
    """テスト環境設定"""
    DB_PATH: str = ":memory:"
    ENVIRONMENT: str = "testing"
```

### 3. エラーハンドリング

```python
# pomodoro/exceptions.py
class PomodoroException(Exception):
    """基底例外"""
    pass

class InvalidTimerStateError(PomodoroException):
    """タイマー状態が無効"""
    pass

class SessionNotFoundError(PomodoroException):
    """セッションが見つからない"""
    pass
```

### 4. REST API 設計

```python
# pomodoro/api/routes.py
from flask import Blueprint, request, jsonify
from pomodoro.exceptions import PomodoroException

def create_timer_routes(timer_service):
    timer_bp = Blueprint('timer', __name__, url_prefix='/api/timer')
    
    @timer_bp.route('/start', methods=['POST'])
    def start():
        """タイマー開始"""
        try:
            data = request.json
            session = timer_service.start_timer(
                data['user_id'],
                data.get('duration', 1500)
            )
            return jsonify(session), 201
        except PomodoroException as e:
            return jsonify({"error": str(e)}), 400
    
    @timer_bp.route('/pause', methods=['POST'])
    def pause():
        """タイマー一時停止"""
        try:
            session = timer_service.pause_timer(request.json['session_id'])
            return jsonify(session), 200
        except PomodoroException as e:
            return jsonify({"error": str(e)}), 400
    
    return timer_bp
```

---

## 実行方法

### セットアップ

```bash
cd 1.pomodoro
pip install -r requirements.txt
```

### 開発サーバー起動

```bash
python app.py
# または
flask run
```

### テスト実行

```bash
# 全テスト実行
pytest

# 単体テストのみ
pytest tests/test_timer_service.py -v

# カバレッジ確認
pytest --cov=pomodoro tests/

# 特定のテストマーク
pytest -m "unit" tests/
```

---

## 設計原則の優先度

| 原則 | 重要度 | 理由 |
|------|--------|------|
| **単一責任の原則（SRP）** | 🔴 高 | 各レイヤーが明確な責務を持つ |
| **オープン・クローズド原則（OCP）** | 🔴 高 | リポジトリ抽象化により拡張可能 |
| **リスコフの置換原則（LSP）** | 🟡 中 | モック実装との互換性 |
| **インターフェース分離原則（ISP）** | 🟡 中 | 不要な依存関係を避ける |
| **依存性逆転原則（DIP）** | 🔴 高 | DI により実装に依存しない |

---

## まとめ

このアーキテクチャは以下を実現します：

✅ **テスタビリティ** - DI とモックにより単体テストが容易  
✅ **保守性** - 関心の分離により変更の影響が限定的  
✅ **拡張性** - リポジトリ抽象化により DB 変更が容易  
✅ **再利用性** - Services をCLI など別インターフェースでも使用可能
