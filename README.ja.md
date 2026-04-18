[![header](https://capsule-render.vercel.app/api?type=soft&color=B71C1C&height=220&section=header&text=payup&fontSize=52&fontColor=FFFFFF&fontAlignY=42&desc=%E3%82%AA%E3%83%95%E3%83%A9%E3%82%A4%E3%83%B3%E8%AB%8B%E6%B1%82%E6%9B%B8%E3%82%B8%E3%82%A7%E3%83%8D%E3%83%AC%E3%83%BC%E3%82%BF%E3%83%BC&descAlignY=62&descSize=18&descColor=FFFFFFCC)](https://github.com/izag8216/payup)

[English](README.md) | Japanese

**payup** はクラウド不要、API不要の請求書ジェネレーターです。JSONまたはYAMLで請求内容を定義し、プロフェッショナルなPDFを生成。アカウント登録もサブスクリプションも不要。データはすべてローカルに残ります。

## 特徴

- JSON / YAML形式の請求書定義
- プロフェッショナルなPDF出力（A4、スタイリッシュなテーブル、アクセントカラー）
- クライアント管理（保存・再利用・参照）
- 多通貨対応（通貨記号の位置も設定可能）
- 多言語ラベル（英語、日本語）
- 税率・支払条件・注文番号の設定
- 自動請求番号管理と保存
- 年度・通貨別の売上集計
- 外部API不要（fpdf2 + SQLite）

## インストール

```bash
pip install payup
```

## クイックスタート

### 1. 初期設定

```bash
payup init
```

`~/.payup/config.yml` にビジネス情報を記載。

### 2. クライアント追加

```bash
payup client add acme --name "Acme Corp" --email "billing@acme.com"
```

### 3. 請求書作成

`invoice.json`:

```json
{
  "invoice_number": "INV-0001",
  "client_id": "acme",
  "client": "acme",
  "items": [
    {"description": "Web development", "quantity": 10, "unit_price": 5000}
  ],
  "currency": "JPY",
  "currency_symbol": "\u00a5",
  "tax_rate": 0.10
}
```

### 4. PDF生成

```bash
payup generate --from invoice.json --lang ja
# 出力: INV-0001.pdf
```

## コマンド一覧

| コマンド | 説明 |
|---------|------|
| `payup init` | 設定ディレクトリとサンプル設定を作成 |
| `payup generate --from <file>` | JSON/YAMLからPDF生成 |
| `payup list [--year N]` | 保存済み請求書の一覧 |
| `payup total [--year N]` | 売上サマリー |
| `payup client add <id> --name <n>` | クライアント追加 |
| `payup client list` | クライアント一覧 |
| `payup client remove <id>` | クライアント削除 |
| `payup config` | 現在の設定を表示 |

## CJK対応（日本語・中国語・韓国語）

日本語ラベルを使用する場合、Noto Sans CJK等のTTFフォントを `~/.payup/fonts/NotoSansCJKsc-VF.ttf` に配置してください。自動検出されます。

## 開発

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest              # テスト実行（62テスト）
ruff check src/     # リント
```

## ライセンス

[MIT](LICENSE)
