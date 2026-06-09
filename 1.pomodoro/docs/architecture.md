# アーキテクチャ概要

ポモドーロタイマーアプリケーションの現在の実装アーキテクチャを説明します。

---

## システム構成

Flask を使用したサーバーサイドレンダリング Web アプリケーションです。フロントエンドは純粋な HTML/CSS/JavaScript で構成されており、ブラウザ内タイマーとバックエンド API を組み合わせて動作します。

````
ブラウザ
 ├─ HTML テンプレート（Jinja2）
 ├─ CSS（static/css/style.css）
 └─ JavaScript
     ├─ api.js    — バックエンド API との通信
     ├─ timer.js  — クライアントサイドのカウントダウン処理
     └─ ui.js     — DOM 操作・イベント制御

Flask サーバー（app.py）
 └─ Blueprint（/api/timer）
     └─ TimerService
         └─ InMemorySessionRepository
````

---

## ディレクトリ構成

````
1.pomodoro/
├── app.py                              # アプリケーションファクトリ
├── config.py                           # 設定クラス
├── requirements.txt
├── .env
├── pomodoro/
│   ├── __init__.py
│   ├── models.py                       # データクラス定義
│   ├── exceptions.py                   # カスタム例外
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py                   # Flask Blueprint・ルーティング
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── base.py                     # 抽象基底クラス
│   │   └── session_repository.py       # インメモリ実装
│   └── services/
│       ├── __init__.py
│       ├── timer_service.py            # タイマーのビジネスロジック
│       └── statistics_service.py       # 統計のビジネスロジック
├── static/
│   ├── css/style.css
│   └── js/
│       ├── api.js
│       ├── timer.js
│       └── ui.js
├── templates/
│   ├── base.html
│   └── index.html
└── tests/
    ├── conftest.py
    ├── test_api_routes.py
    ├── test_timer_service.py
    ├── test_statistics_service.py
    ├── test_session_repository.py
    └── mocks/
        └── mock_repository.py
````

---

## レイヤー設計

### 1. プレゼンテーション層（Presentation Layer）

**構成ファイル：** `templates/`, `static/`

ユーザーインターフェースを担当します。`base.html` が共通の HTML 構造を定義し、`index.html` がメインコンテンツを提供します。JavaScript はブラウザ内でカウントダウンを処理し、バックエンドにはセッション状態の永続化のみを依頼します。

---

### 2. API 層（API Layer）

**構成ファイル：** `pomodoro/api/routes.py`

Flask の `Blueprint` を使用して `/api/timer` プレフィックス下にエンドポイントを定義します。

```python
def create_timer_routes(timer_service):
    timer_bp = Blueprint("timer", __name__, url_prefix="/api/timer")
    # ...
    return timer_bp
```

`create_timer_routes(timer_service)` 関数でサービスを受け取り、Blueprint を返すファクトリパターンを採用しています。これにより依存性の注入が可能になっています。

**実装済みエンドポイント：**

- `POST /api/timer/start`
- `POST /api/timer/pause`
- `POST /api/timer/stop`

---

### 3. ビジネスロジック層（Service Layer）

**構成ファイル：** `pomodoro/services/`

#### TimerService

セッション管理のビジネスロジックを担当します。リポジトリへの委譲のみを行うシンプルな実装です。

```python
class TimerService:
    def __init__(self, repository):
        self.repository = repository

    def start_timer(self, user_id: str, duration: int) -> dict: ...
    def pause_timer(self, session_id: str) -> dict: ...
    def stop_timer(self, session_id: str) -> dict: ...
```

#### StatisticsService

セッション統計を計算します。現在は `get_today_count()` のみ実装されています。

```python
class StatisticsService:
    def __init__(self, repository):
        self.repository = repository

    def get_today_count(self, user_id: str) -> int: ...
```

> **注意：** `StatisticsService` は `app.py` に登録されておらず、API エンドポイントからは現在呼び出せません。

---

### 4. データアクセス層（Repository Layer）

**構成ファイル：** `pomodoro/repositories/`

抽象基底クラス `SessionRepository`（`base.py`）でインターフェースを定義し、`InMemorySessionRepository`（`session_repository.py`）で実装しています。

```python
class SessionRepository(ABC):
    @abstractmethod
    def create_session(self, user_id: str, duration: int) -> dict: ...

    @abstractmethod
    def get_session(self, session_id: str) -> dict: ...

    @abstractmethod
    def update_session(self, session_id: str, data: dict) -> dict: ...

    @abstractmethod
    def get_user_sessions(self, user_id: str, today: bool = False) -> list[dict]: ...
```

現在のリポジトリ実装はインメモリ（Python 辞書）を使用しています。サーバー再起動でデータが消える点に注意してください。

---

## アプリケーション起動フロー

`app.py` の `create_app()` 関数がアプリケーション全体を初期化します。

```python
def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)

    repository = InMemorySessionRepository()
    timer_service = TimerService(repository)

    app.register_blueprint(create_timer_routes(timer_service))

    @app.route("/")
    def index():
        return render_template("index.html")

    return app
```

---

## 設定管理

`config.py` で環境別の設定クラスを定義しています。

| クラス | 用途 | 特徴 |
|--------|------|------|
| `Config` | 基底クラス | 環境変数から設定を読み込む |
| `DevelopmentConfig` | 開発環境 | `DEBUG=True` |
| `TestConfig` | テスト環境 | `TESTING=True`, `DB_PATH=":memory:"` |

環境変数で上書き可能な設定：

| 環境変数 | デフォルト値 | 説明 |
|---------|------------|------|
| `WORK_DURATION` | `1500` | 作業時間（秒） |
| `BREAK_DURATION` | `300` | 休憩時間（秒） |
| `DB_PATH` | `"pomodoro.db"` | DB パス（現在未使用） |

---

## 依存関係

````
app.py
 └─ DevelopmentConfig（config.py）
 └─ InMemorySessionRepository（repositories/session_repository.py）
     └─ SessionRepository（repositories/base.py）
 └─ TimerService（services/timer_service.py）
 └─ create_timer_routes（api/routes.py）
````

---

## テスト構成

依存性の注入（DI）により、各レイヤーを独立してテストできます。

| テストファイル | 対象 |
|--------------|------|
| `test_timer_service.py` | `TimerService` の単体テスト |
| `test_statistics_service.py` | `StatisticsService` の単体テスト |
| `test_session_repository.py` | `InMemorySessionRepository` の単体テスト |
| `test_api_routes.py` | API エンドポイントの統合テスト |

`tests/mocks/mock_repository.py` は `InMemorySessionRepository` を継承した `MockSessionRepository` を提供します（現在は実装の差異なし）。
