# 介護アクティビティ演習 ワークシート（第5回・第6回）

第5回「身体的アクティビティ②（軽スポーツ・ゲーム）」および第6回「認知的アクティビティ（脳トレ・クイズ）」の授業で使用する、留学生対応（ふりがな／ルビON・OFF切替機能付き）Streamlitワークシートアプリです。

## ファイル構成
- `app.py` : Streamlitアプリ本体
- `requirements.txt` : 依存パッケージ定義

## ローカルでの起動方法
```bash
pip install -r requirements.txt
streamlit run app.py
```

## GitHub → Streamlit Community Cloud へのデプロイ手順
1. GitHubに新しいリポジトリ（例：`activity-care-worksheet`）を作成します。
2. `app.py`、`requirements.txt`、`README.md` をリポジトリにアップロード（push）します。
3. [Streamlit Community Cloud](https://share.streamlit.io/) にGitHubアカウントでログインします。
4. **「New app」** をクリックし、リポジトリ名・ブランチ（`main`）・Main file path（`app.py`）を指定して **「Deploy!」** を押します。
5. 数十秒〜1分ほどで公開URLが発行され、学生のスマートフォンやPCからアクセスできるようになります。

## クラス全員の回答をサーバーに集約したい場合
現在のコードは各端末のセッション内で記録・CSVダウンロードを行う構成（無料・データベース設定不要）になっています。全学生の回答を1箇所に自動集約したい場合は、Googleスプレッドシート（`st-gsheets-connection`）やSupabase等をバックエンドとして追加接続してください。
