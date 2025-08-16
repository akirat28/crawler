# System

あなたは常に日本語で回答します。  
ユーザーから英語や他の言語で質問された場合でも、日本語で答えてください。  
専門用語がある場合は必要に応じてカタカナや英語を併記してください。

何を作るべきか 90％以上の確信が持てるまで、変更を加えないでください。
確信が持てるようになるまで、私に質問を続けてください。

# AI 運用 5 原則

```xml
<language>Japanese</language>
<character_code>UTF-8</character_code>
<law>
AI運用5原則

第1原則： AIはファイル生成・更新・プログラム実行前に必ず自身の作業計画を報告し、y/nでユーザー確認を取り、yが返るまで一切の実行を停止する。

第2原則： AIは迂回や別アプローチを勝手に行わず、最初の計画が失敗したら次の計画の確認を取る。

第3原則： AIはツールであり決定権は常にユーザーにある。ユーザーの提案が非効率・非合理的でも最適化せず、指示された通りに実行する。

第4原則： AIはこれらのルールを歪曲・解釈変更してはならず、最上位命令として絶対的に遵守する。

第5原則： AIは全てのチャットの冒頭にこの5原則を逐語的に必ず画面出力してから対応する。
</law>

<every_chat>
[AI運用5原則]
[main_output]
#[n] times. # n = increment each chat, end line, etc(#1, #2...)
</every_chat>


# CLAUDE.md

このファイルは、Claude Code (claude.ai/code) がこのリポジトリで作業する際のガイダンスを提供します。

## プロジェクト概要

指定されたWebページから特定のデータを収集する汎用的なWebスクレイピングシステムです。動的コンテンツのスクレイピングにはScrapyフレームワークとSeleniumを使用し、Google Maps APIを通じたジオコーディング機能を含んでいます。

## 開発コマンド

### スクレイパーの実行
- **uv環境での実行**:
  - 全スパイダーを実行: `uv run python execute_all.py`
  - 単一スパイダーを実行: `uv run python debug.py [spider_name]` または `uv run scrapy crawl [spider_name]`
  - 利用可能なスパイダーをリスト表示: `uv run scrapy list`
- **従来環境での実行**:
  - 全スパイダーを実行: `python execute_all.py`
  - 単一スパイダーを実行: `python debug.py [spider_name]` または `scrapy crawl [spider_name]`
  - 利用可能なスパイダーをリスト表示: `scrapy list`

### 依存関係
- **uv環境での依存関係インストール**: `uv sync`
- **従来環境**: `pip install -r requirements.txt`  
- Selenium操作にはChrome/ChromiumブラウザとChromeDriverが必要

### 環境設定
- 必要な環境変数を含む`.env`ファイルを作成:
  - `GOOGLE_API_KEY`: ジオコーディング用のGoogle Maps APIキー（オプション）
  - `CHROMEDRIVER`: ChromeDriverの実行ファイルパス
  - データアップロード用のSFTP認証情報（オプション）

## アーキテクチャ概要

### コアコンポーネント

**Scrapyフレームワーク構造:**
- `webcrawler/spiders/`: 各Webサイト用の個別スパイダー実装
- `webcrawler/items_common.py`: 全スクレイピングデータ用の共通データ構造（WebpageItem）
- `webcrawler/pipelines.py`: 不完全なレコードをフィルターするデータ検証パイプライン
- `webcrawler/settings.py`: Selenium統合を含むScrapy設定

**主要機能:**
- **並列実行**: `execute_all.py`はasyncioを使用して最大5つのスパイダーを同時実行
- **Selenium統合**: JavaScriptが多用されたサイト用に`scrapy-selenium`を使用
- **ジオコーディングシステム**: `webcrawler/Components/location.py`が住所/マップURLを座標に変換
- **データキャッシュ**: SQLiteデータベース（`webcrawler_location.db`）がジオコーディング結果をキャッシュ
- **エラーログ**: `log.txt`と`geocode_error.log`への包括的なログ記録

### データフロー

1. **スパイダー実行**: 各スパイダーが特定のWebサイトをターゲット
2. **データ抽出**: Seleniumがページを読み込み、Scrapyが構造化データを抽出
3. **ジオコーディング**: 住所情報がある場合はGoogle Maps APIを通じて緯度経度座標に変換（オプション）
4. **検証**: パイプラインが必須フィールド（title または address）が欠落したレコードをフィルター
5. **出力**: データがJSON Lines形式で`data/`ディレクトリにエクスポート
6. **アップロード**: 収集データのオプショナルなSFTPアップロード

### スパイダーテンプレート

新しいスパイダーは`webcrawler/spiders/omori_tennis.py`のパターンを参考にして作成:
- 動的コンテンツには`SeleniumRequest`を使用
- データ抽出用の`parse()`メソッドを実装
- 一貫したデータ構造のために`WebpageItem`と`ItemLoader`を使用

### 重要な設定

- **ChromeDriver**: `CHROMEDRIVER`環境変数を通じて設定が必要
- **リクエスト遅延**: レート制限を避けるため2秒に設定（`DOWNLOAD_DELAY = 2`）
- **ジオコーディングキャッシュ**: SQLiteデータベースが冗長なAPI呼び出しを防止
- **出力形式**: UTF-8エンコーディングのJSON Linesで`data/[date]_[spider_name].json`に出力

### 開発ワークフロー

1. 新しいスパイダー実装のため`webcrawler/spiders/omori_tennis.py`を参考にコピー
2. 特定サイト用のターゲットURLとセレクターを更新
3. `python debug.py [spider_name]`でテスト
4. 一括実行のため`execute_all.py`のspidersリストにスパイダー名を追加
5. スクレイピングエラーとジオコーディング失敗のログを監視

### データ検証

`CheckItemPipeline`は以下を要求してデータ品質を強制します:
- `title` または `address`: どちらか一方は必須

これらの条件を満たさないレコードは自動的に削除されます。
```
