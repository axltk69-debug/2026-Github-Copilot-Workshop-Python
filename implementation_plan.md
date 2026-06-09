# Pomodoro Timer Web Application - 段階的実装計画

## 📋 概要

このドキュメントは、ポモドーロタイマーアプリケーションを段階的に実装するための詳細な計画です。
各フェーズは独立した動作可能な成果物を目指します。

---

## 🎯 実装の原則

### マイルストーン指向
各フェーズ完了後に、**動作するアプリケーション**が存在する状態を目指す

### 粒度管理
- **大粒度**：Phase（1-4週間単位）
- **中粒度**：Sprint（3-5日単位）
- **小粒度**：Task（1-2日単位）

### テスト駆動開発（TDD）
各実装段階で、単体テストと統合テストを同時に進める

---

## Phase 1: コア機能（Day 1-3）

### 目標
**基本的なタイマー機能が動作する状態**

動作イメージ：
```
1. ブラウザで http://localhost:5000 にアクセス
2. 「Start」ボタンをクリック
3. 25分のカウントダウンが表示される
4. 数字が1秒ごとに減少する
5. 「Pause」「Stop」で操作可能
```

### 実装順序

#### Sprint 1-1: プロジェクト基盤構築（Day 1 - 午前）

**目标：** Flask アプリケーション起動可能な状態

| # | タスク | 成果物 | 時間 |
|----|--------|--------|------|
| 1.1.1 | 依存パッケージ定義 | `requirements.txt` | 15分 |
| 1.1.2 | 環境設定ファイル作成 | `.env`, `config.py` | 30分 |
| 1.1.3 | Flask アプリケーション初期化 | `app.py` | 30分 |
| 1.1.4 | テンプレートディレクトリ構成 | `templates/base.html`, `index.html` | 30分 |
| 1.1.5 | 静的ファイルディレクトリ構成 | `static/css/style.css`, `static/js/` | 15分 |

**チェックポイント：**
```bash
# 起動確認
python app.py

# ブラウザで確認
curl http://localhost:5000
# → index.html が表示される
```

---

#### Sprint 1-2: バックエンド - モデル・リポジトリ（Day 1 - 午後）

**目标：** ビジネスロジックとデータ永続化の基盤完成

| # | タスク | ファイル | 時間 |
|----|--------|---------|------|
| 1.2.1 | 例外クラス定義 | `pomodoro/exceptions.py` | 20分 |
| 1.2.2 | データモデル定義 | `pomodoro/models.py` | 30分 |
| 1.2.3 | リポジトリ抽象基底クラス | `pomodoro/repositories/base.py` | 30分 |
| 1.2.4 | SQLite リポジトリ実装 | `pomodoro/repositories/session_repository.py` | 60分 |
| 1.2.5 | DB 初期化スクリプト | `pomodoro/db.py`（オプション） | 20分 |

**チェックポイント：**
```python
# Python REPL で確認
from pomodoro.repositories.session_repository import SQLiteSessionRepository
repo = SQLiteSessionRepository("pomodoro.db")
session = repo.create_session("user1", 1500)
print(session)  # → セッション ID 返却
```

---

#### Sprint 1-3: バックエンド - ビジネスロジック（Day 2 - 午前）

**目标：** タイマーロジック実装完了

| # | タスク | ファイル | 時間 |
|----|--------|---------|------|
| 1.3.1 | TimerService クラス定義 | `pomodoro/services/timer_service.py` | 60分 |
| 1.3.2 | API ルーター基本実装 | `pomodoro/api/routes.py` | 45分 |
| 1.3.3 | Flask へのルーター登録 | `app.py` 修正 | 15分 |

**実装する API エンドポイント：**
- `POST /api/timer/start` - タイマー開始
- `POST /api/timer/pause` - 一時停止
- `POST /api/timer/stop` - 停止
- `GET /api/timer/status` - 状態取得

**チェックポイント：**
```bash
# API テスト
curl -X POST http://localhost:5000/api/timer/start \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user1", "duration":1500}'

# → {"id":"...", "status":"running", ...}
```

---

#### Sprint 1-4: フロントエンド - UI 基本実装（Day 2 - 午後）

**目标：** タイマー表示・基本操作が機能する状態

| # | タスク | ファイル | 時間 |
|----|--------|---------|------|
| 1.4.1 | HTML レイアウト実装 | `templates/index.html` | 45分 |
| 1.4.2 | CSS スタイル基本 | `static/css/style.css` | 45分 |
| 1.4.3 | JavaScript - API 通信 | `static/js/api.js` | 45分 |
| 1.4.4 | JavaScript - タイマーロジック | `static/js/timer.js` | 60分 |
| 1.4.5 | JavaScript - UI 制御 | `static/js/ui.js` | 45分 |

**UI 要素：**
```
┌────────────────────────────┐
│  Pomodoro Timer            │
├────────────────────────────┤
│                            │
│         25:00              │  ← 大きく表示
│                            │
│    [Start]  [Pause]  [Stop]│  ← ボタン
│                            │
│   Status: Ready            │
│   Today: 0 sessions        │
│                            │
└────────────────────────────┘
```

**チェックポイント：**
```
1. ブラウザで http://localhost:5000 開く
2. 「Start」ボタンをクリック
3. 25:00 が表示される
4. 数字が減少する（24:59, 24:58, ...）
5. 「Pause」「Stop」で操作可能
```

---

#### Sprint 1-5: テスト基盤・単体テスト（Day 3）

**目标：** Phase 1 の機能をテストでカバー

| # | タスク | ファイル | 時間 |
|----|--------|---------|------|
| 1.5.1 | pytest 設定 | `tests/conftest.py` | 30分 |
| 1.5.2 | モック実装 | `tests/mocks/mock_repository.py` | 30分 |
| 1.5.3 | TimerService テスト | `tests/test_timer_service.py` | 60分 |
| 1.5.4 | Repository テスト | `tests/test_session_repository.py` | 45分 |
| 1.5.5 | API 統合テスト | `tests/test_api_routes.py` | 60分 |

**テストカバレッジ目標：** 80%+

**チェックポイント：**
```bash
pytest --cov=pomodoro tests/
# カバレッジ表示
```

---

### Phase 1 完了条件

✅ **機能的**
- [ ] アプリケーション起動可能
- [ ] 25分のカウントダウン動作
- [ ] 一時停止・停止機能動作
- [ ] API エンドポイント動作確認

✅ **テスト**
- [ ] ユニットテスト実行可能
- [ ] テストカバレッジ 80%+
- [ ] 統合テスト実行可能

✅ **ドキュメント**
- [ ] README.md にセットアップ手順記載

---

## Phase 2: 統計機能・セッション管理（Day 4-5）

### 目標
**統計情報の追跡・セッション履歴表示**

動作イメージ：
```
- 本日の完了セッション数を表示
- セッション履歴を一覧表示
- 週間・月間統計情報を表示
```

### 実装順序

#### Sprint 2-1: バックエンド - 統計ロジック（Day 4 - 午前）

| # | タスク | ファイル | 時間 |
|----|--------|---------|------|
| 2.1.1 | StatisticsService 実装 | `pomodoro/services/statistics_service.py` | 60分 |
| 2.1.2 | リポジトリメソッド追加 | `session_repository.py` 拡張 | 45分 |
| 2.1.3 | 統計 API エンドポイント | `routes.py` 拡張 | 30分 |

**追加 API エンドポイント：**
- `GET /api/statistics/today`
- `GET /api/statistics/weekly`
- `GET /api/statistics/monthly`

---

#### Sprint 2-2: フロントエンド - 統計表示（Day 4 - 午後）

| # | タスク | ファイル | 時間 |
|----|--------|---------|------|
| 2.2.1 | 統計情報表示 HTML | `templates/index.html` 拡張 | 30分 |
| 2.2.2 | 統計表示 CSS | `style.css` 拡張 | 30分 |
| 2.2.3 | 統計取得・表示 JS | `static/js/ui.js` 拡張 | 45分 |

---

#### Sprint 2-3: セッション履歴・テスト（Day 5）

| # | タスク | ファイル | 時間 |
|----|--------|---------|------|
| 2.3.1 | セッション履歴表示実装 | `templates/index.html` 拡張 | 45分 |
| 2.3.2 | セッション履歴 CSS | `style.css` 拡張 | 30分 |
| 2.3.3 | 統計・履歴テスト追加 | テストファイル拡張 | 60分 |

---

### Phase 2 完了条件

✅ **機能的**
- [ ] 統計情報 API 動作確認
- [ ] 統計情報画面表示
- [ ] セッション履歴表示

✅ **テスト**
- [ ] StatisticsService テスト
- [ ] 統計 API テスト

---

## Phase 3: 拡張機能・ポーランド（Day 6-7）

### 目標
**ユーザー体験向上・追加機能**

### Sprint 3-1: 通知・モード切り替え

| # | タスク | 内容 | 時間 |
|----|--------|------|------|
| 3.1.1 | タイマー完了通知 | 音声・ブラウザ通知 | 60分 |
| 3.1.2 | 作業/休憩モード切り替え | UI・ロジック | 60分 |
| 3.1.3 | キー操作対応 | キーボード操作 | 45分 |

### Sprint 3-2: UI ポーランド

| # | タスク | 内容 | 時間 |
|----|--------|------|------|
| 3.2.1 | アニメーション効果追加 | CSS トランジション | 30分 |
| 3.2.2 | レスポンシブ対応 | モバイル対応 | 45分 |
| 3.2.3 | ダークモード対応 | CSS 変数利用 | 30分 |

### Sprint 3-3: ドキュメント・デプロイ準備

| # | タスク | 内容 | 時間 |
|----|--------|------|------|
| 3.3.1 | README.md 完成 | セットアップ・使用方法 | 45分 |
| 3.3.2 | Docker 対応 | Dockerfile 作成 | 60分 |
| 3.3.3 | 全テスト実行・確認 | テストカバレッジ確認 | 30分 |

---

## 📊 スケジュール概要

```
Day 1: 基盤構築 + バックエンド基本
  ├─ 午前: Flask 初期化、テンプレート設定
  └─ 午後: モデル、リポジトリ、DB

Day 2: バックエンド完成 + フロントエンド基本
  ├─ 午前: TimerService、API ルーター
  └─ 午後: HTML、CSS、JavaScript

Day 3: テスト・品質保証
  ├─ 終日: 単体テスト、統合テスト

Day 4-5: 統計機能・セッション管理
  ├─ Day 4: 統計ロジック実装
  └─ Day 5: 統計表示・テスト

Day 6-7: 拡張機能・ポーランド
  ├─ Day 6: 通知、モード切り替え
  └─ Day 7: UI 改善、ドキュメント
```

---

## 🔄 段階的実装の流れ（詳細フロー）

### 実装パターン：最小フィーチャー → テスト → 拡張

各タスクで以下を繰り返します：

```
1. 実装計画立案
   ↓
2. テストケース作成（TDD）
   ↓
3. 実装
   ↓
4. テスト実行
   ↓
5. リファクタリング
   ↓
6. コミット
```

### 例：Sprint 1-3（TimerService）での流れ

```
Step 1: テストケース作成
  └─ test_timer_service.py に空のテスト関数作成

Step 2: 最小限の実装
  └─ TimerService クラス作成、start_timer() だけ実装

Step 3: テスト実行
  └─ pytest tests/test_timer_service.py

Step 4: pause_timer() 実装
  └─ テストを追加 → 実装 → テスト実行

Step 5: リファクタリング
  └─ エラーハンドリング追加、ドキュメント記載

Step 6: 統合テスト
  └─ API ルーター経由のテスト実装
```

---

## 🛠️ 各 Phase 間の依存関係

```
Phase 1: コア機能
  ├─ 必須: app.py, models.py, services, repositories
  ├─ 必須: API routes, HTML, CSS, JavaScript
  └─ 必須: 単体テスト、統合テスト

        ↓ 依存

Phase 2: 統計機能
  ├─ 依存: Phase 1 の全コンポーネント
  ├─ 追加: StatisticsService
  ├─ 追加: セッション管理 API
  └─ 追加: 統計表示 UI

        ↓ 依存

Phase 3: 拡張機能
  ├─ 依存: Phase 1 + Phase 2
  ├─ 追加: 通知機能
  ├─ 追加: UI ポーランド
  └─ 追加: ドキュメント整備
```

---

## 📈 進捗追跡

### チェックリスト形式での追跡

各フェーズで以下を確認：

```markdown
## Phase 1 進捗

### Sprint 1-1
- [ ] requirements.txt 作成
- [ ] config.py 実装
- [ ] app.py 実装
- [ ] Flask 起動確認

### Sprint 1-2
- [ ] models.py 実装
- [ ] exceptions.py 実装
- [ ] session_repository.py 実装
- [ ] DB 動作確認

...

### 進捗率
- ✅ 完了: 8/45 (18%)
- 🔄 進行中: 3/45 (7%)
- ⏳ 未開始: 34/45 (76%)
```

---

## 🎯 リスク管理・調整ポイント

### 遅延対策

**Priority 調整**
```
高優先度（絶対実装）:
  ├─ タイマー基本機能
  ├─ API ルーター
  └─ 基本 UI

中優先度（できれば実装）:
  ├─ 統計機能
  ├─ セッション履歴
  └─ テスト充実

低優先度（あれば良い）:
  ├─ 通知機能
  ├─ アニメーション
  └─ Docker 対応
```

**時間削減ポイント**
- CSS フレームワーク活用（Bootstrap など）
- テストの選別（最重要なテストに集中）
- デプロイ関連は後回し

### 追加時間が出た場合

```
1. テストカバレッジ向上
2. コード品質改善（リファクタリング）
3. UI/UX 改善
4. ドキュメント充実
5. デプロイ対応
```

---

## 📝 実装ガイドライン

### コミット粒度

各 Sprint ごと、または主要機能実装後にコミット

```bash
git commit -m "feat(phase1): Implement TimerService with start/pause/stop"
git commit -m "test(phase1): Add TimerService unit tests"
git commit -m "feat(api): Add /api/timer endpoints"
```

### ブランチ戦略

```
main
  ├─ develop (開発ブランチ)
  │   ├─ feature/phase1-core (Phase 1 実装)
  │   ├─ feature/phase2-statistics (Phase 2 実装)
  │   └─ feature/phase3-polish (Phase 3 実装)
  └─ ...
```

### 定期的なレビューポイント

- **Daily**：テスト実行、linting 確認
- **Sprint 終了時**：機能動作確認、リファクタリング
- **Phase 終了時**：統合テスト、ドキュメント確認

---

## 🎓 学習リソース参照

各フェーズで参照すべきドキュメント：

| フェーズ | 参照ドキュメント |
|---------|-----------------|
| Phase 1 | architecture.md, features.md |
| Phase 2 | architecture.md (Business Logic Layer) |
| Phase 3 | 外部リソース、ベストプラクティス |

---

## まとめ

この実装計画は以下の特徴を持ちます：

✅ **段階的**：各フェーズで動作するアプリケーションを実現  
✅ **テスト重視**：TDD による品質確保  
✅ **柔軟性**：優先度調整による対応可能  
✅ **追跡可能**：進捗管理が容易  
✅ **学習効果**：アーキテクチャを段階的に習得可能

推奨開始日時：**Day 1 午前 9:00**
予定終了日時：**Day 7 夕方 17:00**
