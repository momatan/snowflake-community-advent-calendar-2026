# Snowflake community advent calendar

英語のクリスマス風カレンダー。掲載内容は `data/posts.csv` で管理し、アプリは投稿の紹介に専念します。

## ローカル起動

Python 3.12 を推奨します。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## サンプルの確認

- 初期設定は2026年、架空の参加者15人と空き枠10件です。
- 投稿URLはすべて説明用のexample.comです。実際の記事ではありません。
- `Sample calendar · Preview different dates` を開き、12月10日などを指定すると公開済みの表示を確認できます。
- 初期表示は実際のUTC日付です。12月前はリンクが表示されません。
- サンプルの12月16日はURL未登録で、当日以降に `Link coming soon` と表示します。

## 本番データへの切り替え

1. `data/sample_posts.csv` をひな型として、UTF-8の `data/posts.csv` を作成します。
2. `settings.toml` の `sample_data = false` に変更します。日付プレビューは表示されなくなり、サーバーの現在日付だけで公開を判定します。
3. 変更を反映します。以降はCSVを差し替えるだけで更新できます。

CSVの列：

| 列 | 内容 |
|---|---|
| day | 1〜25の日付。重複不可 |
| name | 表示名。空欄なら準備中の枠 |
| country | 国や地域 |
| community | 都市・コミュニティ名（任意）。例：Boston。空欄・列なしでも利用可能 |
| title | 投稿タイトル |
| url | 投稿URL。後日追加可。http/httpsのみ |
| format | blog または video |

- 国・地域名の下に都市・コミュニティ名を表示します。未入力なら国・地域名だけを表示します。同じ国の複数コミュニティを別の日に掲載できます。
- 名前・国や地域・都市・コミュニティ名は公開前から表示します。タイトルとURLは当日の00:00 UTCに解禁します。
- `settings.toml` の `surprise_mode = false` にすると、以前のようにタイトルを公開前から表示できます。URLの公開日は変わりません。
- ページを開いたままの場合、新しいリンクを見るには再読み込みしてください。
- URLを非表示にする際は、HTMLにも含めません。
- 公開リポジトリのCSVは誰でも読めます。未公開URLも保存する本番運用では非公開リポジトリを使ってください。- 外部ブログや動画自体の公開日時は各投稿媒体で設定してください。
- メールアドレスなど非公開の個人情報はCSVに入れないでください。

## Streamlit Community Cloudに公開

1. このフォルダのファイルをGitHubリポジトリに登録します。
2. https://share.streamlit.io/ で `Create app` を選択します。
3. リポジトリとブランチを指定し、エントリーポイントを `streamlit_app.py` にします。
4. Python 3.12を選択してデプロイします。閲覧者向けの公開設定を確認し、URLをSlackで共有します。

GitHubへの変更反映でアプリも更新されます。認証・データベース・外部APIは不要です。

公式手順: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## 画像アセット

- 元画像は `assets/images/`、アプリが読むWebP版は `assets/web/` です。元画像を差し替えたら `python scripts/optimize_images.py` を実行してください。
- 公開済みカードは `card_icon_01〜05` を日付順に使い、公開バッジを重ねます。準備中は `card_placeholder`、空き枠は `advent_gift` を使います。
- 画像はCSS変数としてページに1回だけ埋め込んでいます（`images.py`）。

## 検証

```bash
python -m unittest discover -s tests
```
