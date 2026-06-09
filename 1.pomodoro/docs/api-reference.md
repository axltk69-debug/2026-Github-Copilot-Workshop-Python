# API リファレンス

ポモドーロタイマーアプリケーションの REST API エンドポイント一覧です。

---

## ベース URL

````
/api/timer
````

---

## エンドポイント一覧

### `GET /`

メインページ（HTML）を返します。

**レスポンス**

- `200 OK` — `index.html` テンプレートをレンダリングして返す

---

### `POST /api/timer/start`

新しいポモドーロセッションを開始します。

**リクエストボディ（JSON）**

| フィールド | 型 | 必須 | デフォルト | 説明 |
|-----------|-----|------|-----------|------|
| `user_id` | string | 任意 | `"default-user"` | ユーザー識別子 |
| `duration` | integer | 任意 | `1500` | タイマー時間（秒） |

**リクエスト例**

````json
{
  "user_id": "user-1",
  "duration": 1500
}
````

**レスポンス（201 Created）**

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `id` | string | セッション ID |
| `user_id` | string | ユーザー識別子 |
| `type` | string | セッション種別（常に `"work"`） |
| `duration` | integer | タイマー時間（秒） |
| `status` | string | 状態（常に `"running"`） |
| `created_at` | string | 作成日時（ISO 8601 UTC） |
| `completed_at` | null | 完了日時（開始直後は `null`） |

**レスポンス例**

````json
{
  "id": "1",
  "user_id": "user-1",
  "type": "work",
  "duration": 1500,
  "status": "running",
  "created_at": "2026-06-09T06:00:00.000000",
  "completed_at": null
}
````

---

### `POST /api/timer/pause`

指定したセッションを一時停止します。

**リクエストボディ（JSON）**

| フィールド | 型 | 必須 | 説明 |
|-----------|-----|------|------|
| `session_id` | string | 必須 | 対象のセッション ID |

**リクエスト例**

````json
{
  "session_id": "1"
}
````

**レスポンス**

| ステータスコード | 説明 |
|----------------|------|
| `200 OK` | 一時停止成功。更新後のセッションオブジェクトを返す |
| `404 Not Found` | 指定した `session_id` が存在しない |

**200 レスポンス例**

````json
{
  "id": "1",
  "user_id": "user-1",
  "type": "work",
  "duration": 1500,
  "status": "paused",
  "created_at": "2026-06-09T06:00:00.000000",
  "completed_at": null
}
````

**404 レスポンス例**

````json
{
  "error": "session not found"
}
````

---

### `POST /api/timer/stop`

指定したセッションを停止します。

**リクエストボディ（JSON）**

| フィールド | 型 | 必須 | 説明 |
|-----------|-----|------|------|
| `session_id` | string | 必須 | 対象のセッション ID |

**リクエスト例**

````json
{
  "session_id": "1"
}
````

**レスポンス**

| ステータスコード | 説明 |
|----------------|------|
| `200 OK` | 停止成功。更新後のセッションオブジェクトを返す |
| `404 Not Found` | 指定した `session_id` が存在しない |

**200 レスポンス例**

````json
{
  "id": "1",
  "user_id": "user-1",
  "type": "work",
  "duration": 1500,
  "status": "stopped",
  "created_at": "2026-06-09T06:00:00.000000",
  "completed_at": null
}
````

**404 レスポンス例**

````json
{
  "error": "session not found"
}
````

---

## セッションステータス一覧

| ステータス | 説明 |
|-----------|------|
| `running` | タイマーが起動中 |
| `paused` | 一時停止中 |
| `stopped` | 停止済み（リセット済み） |
| `completed` | 完了済み（`update_session` で直接設定） |

---

## 注意事項

- 現在の実装はインメモリストレージ（`InMemorySessionRepository`）を使用しているため、サーバー再起動でデータはリセットされます。
- `resume`（再開）専用エンドポイントは存在しません。再開は `/api/timer/start` で新規セッションを開始してください。
- 統計情報取得エンドポイント（`/api/statistics/*`）は現在実装されていません。
