# KabuBoard

デスクトップ向けの株価ウォッチボードです。

## 目的

- `pywebview` を使い、ローカルで動く銘柄ボードを提供
- 会社PCでも簡単に修正・再ビルドできるように導入手順を整備
- `PyInstaller` で `KabuBoard.exe` を生成可能

## 前提

- Windows 10/11
- Python 3.12（会社PCにインストールされていること）

## 開発者セットアップ

1. リポジトリをコピー/クローン

```powershell
cd C:\path\to\workspace
git clone <repo-url> kabu-board
cd kabu-board
```

2. 仮想環境を作成して有効化

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. 依存パッケージをインストール

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

4. アプリを起動して動作確認

```powershell
python main.py
```

## 変更・修正の流れ

- `main.py` でアプリ起動と `pywebview` 連携を管理
- `yahoo.py` でデータ取得ロジックを制御
- `web/index.html` と `web/stocks_data.js` が UI と自動更新の動作を担う

## EXE 化

ビルド済みの `dist\KabuBoard.exe` が存在しますが、再ビルドする場合は以下を実行します。

```powershell
python -m PyInstaller KabuBoard.spec
```

ビルド結果は `dist\KabuBoard.exe` に出力されます。

## 依存関係

`requirements.txt` に実行時依存を記載しています。

- pywebview==6.2.1
- requests==2.34.2
- PyInstaller==6.21.0

## GitHub で共有する方法

1. GitHub で新しいリポジトリを作成
2. `github-init.ps1` を使ってリポジトリを初期化

```powershell
cd C:\path\to\kabu-board
.\github-init.ps1 -RemoteUrl "https://github.com/<your-org>/kabu-board.git"
```

3. 会社PC では以下を実行

```powershell
git clone https://github.com/<your-org>/kabu-board.git
cd kabu-board
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

> この手順でソースを GitHub に上げれば、会社の PC でも同じ手順で変更・再ビルドできます。

## 注意

- Yahoo Finance API は非公式なエンドポイントを利用しているため、仕様変更や取得制限が起きる可能性があります。
- 修正する際は、`yahoo.py` の `get_snapshot()` / `get_snapshots()` と JS 側の `refreshAll()` の連携を確認してください。
