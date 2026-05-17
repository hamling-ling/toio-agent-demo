# Direct Control Chat

Streamlit + Strands Agent で toio-mcp にアクセスするチャットアプリ

## セットアップ

### 1. 依存パッケージのインストール

```bash
cd src/direct-control-chat
uv sync
```

### 2. AWS 認証情報の設定

AWS CLI での認証情報を使用します。

```
aws configure
```

### 3. アプリの起動

```bash
uv run streamlit run app.py
```

## 使い方

1. AWS 認証情報を設定（`aws configure`）
2. サイドバーでリージョンを確認（デフォルト: us-east-1）
2. チャット欄に自然言語で toio への指示を入力
   - 「前に進んで」
   - 「右に90度回転」
   - 「現在の位置を教えて」

## 必要条件

- toio Core Cube
- Python 3.10+
- AWS credentials with Bedrock access (global.anthropic.claude-sonnet-4-6)
