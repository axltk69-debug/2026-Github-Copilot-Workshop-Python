# データモデル仕様

`pomodoro/models.py` で定義されているデータクラスの仕様です。

---

## Session

ポモドーロセッション（1回の作業・休憩単位）を表します。

```python
@dataclass
class Session:
    id: str
    user_id: str
    type: str
    duration: int
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
```

### フィールド詳細

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `id` | `str` | セッション一意識別子。`InMemorySessionRepository` では連番文字列（`"1"`, `"2"`, ...）が自動採番される |
| `user_id` | `str` | ユーザー識別子。API 未指定時は `"default-user"` |
| `type` | `str` | セッション種別。現在は常に `"work"` |
| `duration` | `int` | セッション時間（秒）。デフォルト `1500`（25分） |
| `status` | `str` | セッション状態。下記「ステータス一覧」参照 |
| `created_at` | `datetime` | セッション作成日時（UTC） |
| `completed_at` | `Optional[datetime]` | セッション完了日時（UTC）。未完了時は `None` |

### ステータス一覧

| ステータス値 | 説明 | 設定タイミング |
|------------|------|--------------|
| `"running"` | 起動中 | `create_session()` 呼び出し時 |
| `"paused"` | 一時停止中 | `pause_timer()` 呼び出し時 |
| `"stopped"` | 停止済み | `stop_timer()` 呼び出し時 |
| `"completed"` | 完了済み | `update_session()` で `status="completed"` を指定したとき。`completed_at` が自動設定される |

### JSON シリアライズ形式

API レスポンスでは辞書（`dict`）形式で返されます。`InMemorySessionRepository` が直接 `dict` を生成するため、`Session` dataclass のインスタンスは API レスポンスには使用されていません。

```json
{
  "id": "1",
  "user_id": "default-user",
  "type": "work",
  "duration": 1500,
  "status": "running",
  "created_at": "2026-06-09T06:00:00.000000",
  "completed_at": null
}
```

---

## TimerState

タイマーの現在状態を表します。

```python
@dataclass
class TimerState:
    session_id: str
    time_remaining: int
    is_running: bool
```

### フィールド詳細

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `session_id` | `str` | 対応するセッションの ID |
| `time_remaining` | `int` | 残り時間（秒） |
| `is_running` | `bool` | タイマーが動作中かどうか |

> **注意：** `TimerState` は現在のコードでは直接使用されていません。タイマー残り時間の管理はフロントエンド（`timer.js` の `PomodoroTimer` クラス）が担当しており、バックエンドは状態を保持しません。

---

## 例外クラス

`pomodoro/exceptions.py` で定義されています。

```python
class PomodoroException(Exception):
    pass

class InvalidTimerStateError(PomodoroException):
    pass

class SessionNotFoundError(PomodoroException):
    pass
```

| クラス名 | 説明 |
|---------|------|
| `PomodoroException` | アプリケーション固有例外の基底クラス |
| `InvalidTimerStateError` | 無効なタイマー状態に対する操作が行われた場合 |
| `SessionNotFoundError` | 指定された ID のセッションが存在しない場合 |

> **注意：** 現在の `routes.py` 実装では、セッションが見つからない場合に例外を送出せず、空辞書を返して `404` レスポンスを返す実装になっています。カスタム例外は現時点では API レイヤーで使用されていません。
