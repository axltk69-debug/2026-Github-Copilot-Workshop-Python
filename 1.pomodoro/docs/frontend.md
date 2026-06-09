# フロントエンドモジュール

`static/js/` および `templates/` の構成と各モジュールの仕様です。

---

## ファイル構成

````
static/
├── css/
│   └── style.css       — アプリケーション全体のスタイル
└── js/
    ├── api.js          — バックエンド API との通信
    ├── timer.js        — クライアントサイドのカウントダウン処理
    └── ui.js           — DOM 操作・イベント制御

templates/
├── base.html           — 共通 HTML 骨格（CSS・JS の読み込みを含む）
└── index.html          — メインページコンテンツ
````

スクリプトの読み込み順は `base.html` で以下のように定義されています：

```html
<script src=".../js/api.js"></script>
<script src=".../js/timer.js"></script>
<script src=".../js/ui.js"></script>
```

`ui.js` が `api.js` と `timer.js` で定義されたシンボルを使用するため、この順序は重要です。

---

## api.js — API 通信モジュール

バックエンドの REST API を呼び出す非同期関数を提供します。すべての関数は `async` であり、レスポンスの JSON を返します。

### `startTimerRequest(duration)`

`POST /api/timer/start` を呼び出してセッションを開始します。

| 引数 | 型 | デフォルト | 説明 |
|------|-----|----------|------|
| `duration` | number | `1500` | タイマー時間（秒） |

**戻り値：** バックエンドから返されるセッションオブジェクト（`id` を含む）

```javascript
const session = await startTimerRequest(1500);
// session.id を後続の操作に使用する
```

---

### `pauseTimerRequest(sessionId)`

`POST /api/timer/pause` を呼び出してセッションを一時停止します。

| 引数 | 型 | 説明 |
|------|-----|------|
| `sessionId` | string | 対象セッションの ID |

---

### `stopTimerRequest(sessionId)`

`POST /api/timer/stop` を呼び出してセッションを停止します。

| 引数 | 型 | 説明 |
|------|-----|------|
| `sessionId` | string | 対象セッションの ID |

---

## timer.js — タイマーロジックモジュール

クライアントサイドでのカウントダウン処理を担う `PomodoroTimer` クラスを提供します。

### `PomodoroTimer` クラス

```javascript
class PomodoroTimer {
  constructor(duration = 1500)
  start(onTick)
  pause()
  stop()
  formatTime(seconds)
}
```

#### `constructor(duration)`

| 引数 | 型 | デフォルト | 説明 |
|------|-----|----------|------|
| `duration` | number | `1500` | 初期タイマー時間（秒） |

インスタンスプロパティ：

| プロパティ | 説明 |
|-----------|------|
| `initialDuration` | コンストラクタで渡された初期時間。`stop()` でのリセットに使用 |
| `timeRemaining` | 現在の残り時間（秒） |
| `intervalId` | `setInterval` の ID。`null` のとき未実行 |

---

#### `start(onTick)`

1秒ごとに `timeRemaining` をデクリメントします。`timeRemaining` が 0 以下になると自動停止します。

| 引数 | 型 | 説明 |
|------|-----|------|
| `onTick` | function | 毎秒呼ばれるコールバック。引数として現在の残り秒数を受け取る |

- 呼び出し時に既存のインターバルを `stop()` してから新規開始します（多重起動防止）。
- `onTick` が関数でない場合はスキップされます。

---

#### `pause()`

カウントダウンを一時停止します。`timeRemaining` は保持されます。`stop()` と異なりリセットは行いません。

---

#### `stop()`

カウントダウンを停止し、`timeRemaining` を `initialDuration` に戻します。

---

#### `formatTime(seconds)`

秒数を `MM:SS` 形式の文字列に変換します。

```javascript
timer.formatTime(90);   // → "01:30"
timer.formatTime(1500); // → "25:00"
```

---

## ui.js — UI 制御モジュール

DOM 操作とイベントハンドリングを担当します。`api.js` と `timer.js` のシンボルを使用します。

### DOM 要素

| ID | 説明 |
|----|------|
| `timer-display` | 残り時間のテキスト表示 (`<p>`) |
| `progress-ring` | 進捗リング (`<div>`、CSS カスタムプロパティ `--progress` で描画） |
| `start-btn` | 開始ボタン |
| `reset-btn` | リセットボタン |

### モジュールスコープ変数

| 変数 | 型 | 説明 |
|------|-----|------|
| `timer` | `PomodoroTimer` | `duration=1500` で初期化されたタイマーインスタンス |
| `activeSessionId` | `string \| null` | 現在アクティブなセッション ID。セッションがない場合は `null` |

---

### `render(seconds)`

`timer-display` のテキストと `progress-ring` の `--progress` CSS カスタムプロパティを更新します。

```javascript
function render(seconds) {
  timerDisplay.textContent = timer.formatTime(seconds);
  const progress = Math.max(0, Math.min(100, (seconds / timer.initialDuration) * 100));
  progressRing.style.setProperty('--progress', progress.toString());
}
```

`--progress` の値は `0`〜`100` の数値で、CSS の `conic-gradient` によってリング状の進捗表示に変換されます。

---

### イベントハンドラ

#### `start-btn` クリック

1. `activeSessionId` が `null` の場合、`startTimerRequest(1500)` を呼び出してセッションを開始し、`activeSessionId` にセッション ID を保存します。
2. `start-btn` を無効化します。
3. `timer.start()` でカウントダウンを開始します。
4. 毎秒 `render(seconds)` を呼び出して表示を更新します。
5. 残り時間が 0 になると `start-btn` を再有効化し、`activeSessionId` を `null` にリセットします。

#### `reset-btn` クリック

1. `activeSessionId` が存在する場合、`stopTimerRequest(activeSessionId)` を呼び出してバックエンドのセッションを停止し、`activeSessionId` を `null` にリセットします。
2. `timer.stop()` でタイマーをリセットします。
3. `start-btn` を再有効化します。
4. `render(timer.timeRemaining)` で表示を初期状態に戻します。

---

## style.css — スタイル

### CSS カスタムプロパティ（変数）

| 変数名 | デフォルト値 | 用途 |
|--------|------------|------|
| `--bg-top` | `#6d6cc8` | 背景グラデーション上部 |
| `--bg-bottom` | `#5f55bb` | 背景グラデーション下部 |
| `--panel` | `#ececf1` | カードパネルの背景色 |
| `--text-main` | `#2f3038` | メインテキスト色 |
| `--muted` | `#767887` | サブテキスト色 |
| `--ring-base` | `#dcdde2` | 進捗リングの未塗りつぶし部分 |
| `--ring-fill` | `#6a76de` | 進捗リングの塗りつぶし部分 |
| `--card` | `#dfe0eb` | 統計カードの背景色 |
| `--progress` | `72` | 進捗リングの塗りつぶし割合（0〜100） |

### 主要コンポーネント

| クラス名 | 説明 |
|---------|------|
| `.app-shell` | 全体ラッパー。最大幅 460px でセンタリング |
| `.window-panel` | メインカードパネル。角丸・パディング付き |
| `.progress-ring` | `conic-gradient` によるリング状プログレスバー |
| `.progress-inner` | リング内側の円形エリア（タイマー数字を含む） |
| `.btn-primary` | グラデーション塗りつぶしボタン（開始） |
| `.btn-outline` | アウトラインボタン（リセット） |
| `.today-card` | 今日の進捗統計カード |

### レスポンシブ対応

`@media (max-width: 600px)` にてフォントサイズを縮小するブレークポイントが設定されています。

---

## HTML テンプレート

### base.html

共通の HTML 骨格を定義します。

- `lang="ja"` で日本語ページとして宣言
- `{% block title %}` でページタイトルを子テンプレートが上書き可能
- `{% block content %}` でメインコンテンツを挿入
- `<body>` 末尾で `api.js` → `timer.js` → `ui.js` の順にスクリプトを読み込む

### index.html

`base.html` を継承したメインページです。以下のセクションで構成されています：

| セクション | 説明 |
|-----------|------|
| ウィンドウヘッダー | タイトル（「ポモドーロタイマー」）と装飾的なウィンドウコントロール |
| モードラベル | 現在のモードを表示（現在は「作業中」固定） |
| 進捗リング | `#progress-ring` と `#timer-display` を含む円形タイマー表示 |
| 操作ボタン | 「開始」（`#start-btn`）と「リセット」（`#reset-btn`） |
| 今日の進捗カード | 完了セッション数と集中時間を表示（現在は静的な値） |

> **注意：** 今日の進捗カードの数値（完了数・集中時間）は現在ハードコードされた静的値です。`StatisticsService` が API に接続されていないため、動的な更新は行われません。
