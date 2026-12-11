import csv
import io
import json
from datetime import datetime
import streamlit as st

st.set_page_config(
    page_title="アクティビティ演習 ワークシート（第5回・第6回）",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded",
)

# カスタムCSS（スマホ・タブレットでも見やすいカードデザイン＆真上のルビ表示）
st.markdown(
    """
    <style>
    .app-title {
        font-size: 1.85rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
        line-height: 2.2;
    }
    .app-caption {
        font-size: 0.9rem;
        color: #64748b;
        margin-bottom: 1.2rem;
        line-height: 2.0;
    }
    .section-heading {
        font-size: 1.25rem;
        font-weight: 700;
        margin: 0.6rem 0 0.6rem 0;
        line-height: 2.1;
    }
    .ruby-card {
        background-color: #f8fafc;
        border-left: 5px solid #2563eb;
        padding: 1rem 1.2rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        line-height: 2.2;
        font-size: 1.05rem;
    }
    .info-card {
        background-color: #eff6ff;
        border-left: 4px solid #3b82f6;
        color: #1e3a8a;
        padding: 0.85rem 1rem;
        border-radius: 0.45rem;
        margin-bottom: 0.9rem;
        line-height: 2.1;
        font-size: 0.95rem;
    }
    .ng-card {
        background-color: #fef2f2;
        border-left: 5px solid #dc2626;
        padding: 0.9rem 1.1rem;
        border-radius: 0.5rem;
        margin-top: 0.8rem;
        margin-bottom: 0.8rem;
        line-height: 2.2;
    }
    .ok-card {
        background-color: #f0fdf4;
        border-left: 5px solid #16a34a;
        padding: 0.9rem 1.1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        line-height: 2.2;
    }
    ruby rt {
        font-size: 0.6em;
        color: #475569;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# セッション状態の初期化
if "submissions" not in st.session_state:
    st.session_state.submissions = []


def r(ruby_html: str, plain_text: str) -> str:
    """HTML描画可能な箇所用：漢字の真上に<ruby>を表示（または通常文字）"""
    return ruby_html if st.session_state.get("show_ruby", True) else plain_text


def lbl(ruby_text: str, plain_text: str) -> str:
    """HTML描画不可のウィジェット（選択肢・ボタン・入力ラベル等）用：カッコ書きフリガナ（または通常文字）"""
    return ruby_text if st.session_state.get("show_ruby", True) else plain_text


# ---------------------------------------------------------
# サイドバー：設定＆基本情報入力
# ---------------------------------------------------------
with st.sidebar:
    st.markdown(
        f"<div class='section-heading'>⚙️ {r('<ruby>設定<rt>せってい</rt></ruby>・メニュー', '設定・メニュー')}</div>",
        unsafe_allow_html=True,
    )
    st.toggle("ふりがな（ルビ）を表示（ひょうじ）する", value=True, key="show_ruby")

    st.divider()
    st.markdown(
        f"<div class='section-heading'>{r('<ruby>学生情報<rt>がくせいじょうほう</rt></ruby>', '学生情報')}</div>",
        unsafe_allow_html=True,
    )
    class_name = st.text_input(lbl("クラス・組（くみ）", "クラス・組"), placeholder="例：1組")
    group_no = st.selectbox(
        lbl("班（はん）", "班"),
        [
            lbl("1班（はん）", "1班"),
            lbl("2班（はん）", "2班"),
            lbl("3班（はん）", "3班"),
            lbl("4班（はん）", "4班"),
            lbl("5班（はん）", "5班"),
            lbl("6班（はん）", "6班"),
        ],
    )
    student_id = st.text_input(lbl("学籍番号（がくせきばんごう）", "学籍番号"), placeholder="例：2026001")
    student_name = st.text_input(lbl("氏名（なまえ）", "氏名"), placeholder="例：グエン・ミン")

    st.divider()
    page_options = [
        lbl("第5回（だい5かい）：軽（けい）スポーツ（風船（ふうせん）バレー・ボッチャ）", "第5回：軽スポーツ（風船バレー・ボッチャ）"),
        lbl("第6回（だい6かい）：脳（のう）トレ・クイズ（ホワイトボード）", "第6回：脳トレ・クイズ（ホワイトボード）"),
        lbl("提出（ていしゅつ）データ確認（かくにん）・ダウンロード（教員用あり）", "提出データ確認・ダウンロード（教員用あり）"),
    ]
    page = st.radio(
        lbl("学習（がくしゅう）ページを選（えら）ぶ", "学習ページを選ぶ"),
        page_options,
    )

# ヘッダー（真上のルビ表示）
st.markdown(
    f"<div class='app-title'>🤝 {r('<ruby>介護<rt>かいご</rt></ruby>アクティビティ<ruby>演習<rt>えんしゅう</rt></ruby> ワークシート', '介護アクティビティ演習 ワークシート')}</div>",
    unsafe_allow_html=True,
)
st.markdown(
    f"<div class='app-caption'>{r('<ruby>第<rt>だい</rt></ruby>5<ruby>回<rt>かい</rt></ruby>（<ruby>身体的<rt>しんたいてき</rt></ruby>アクティビティ②）・<ruby>第<rt>だい</rt></ruby>6<ruby>回<rt>かい</rt></ruby>（<ruby>認知的<rt>にんちてき</rt></ruby>アクティビティ） <ruby>実践記録<rt>じっせんきろく</rt></ruby>アプリ', '第5回（身体的アクティビティ②）・第6回（認知的アクティビティ） 実践記録アプリ')}</div>",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# 第5回：身体的アクティビティ②（風船バレー・ボッチャ）
# ---------------------------------------------------------
if page == page_options[0]:
    st.markdown(
        f"""
        <div class="ruby-card">
        <strong>【{r('<ruby>第<rt>だい</rt></ruby>5<ruby>回<rt>かい</rt></ruby>のゴール', '第5回のゴール')}】</strong><br>
        {r('<ruby>勝<rt>か</rt></ruby>ち<ruby>負<rt>ま</rt></ruby>けよりも「<ruby>全員<rt>ぜんいん</rt></ruby>が<ruby>安全<rt>あんぜん</rt></ruby>に<ruby>楽<rt>たの</rt></ruby>しく<ruby>参加<rt>さんか</rt></ruby>できること」が<ruby>一番<rt>いちばん</rt></ruby><ruby>大切<rt>たいせつ</rt></ruby>です。', '勝ち負けよりも「全員が安全に楽しく参加できること」が一番大切です。')}
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown(
            f"<div class='section-heading'>{r('STEP 1：<ruby>安全管理<rt>あんぜんかんり</rt></ruby>チェック', 'STEP 1：安全管理チェック')}</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"<div class='info-card'>{r('<ruby>第<rt>だい</rt></ruby>2<ruby>回<rt>かい</rt></ruby>で<ruby>学<rt>まな</rt></ruby>んだ「<ruby>車椅子<rt>くるまいす</rt></ruby>を<ruby>止<rt>と</rt></ruby>めた<ruby>状態<rt>じょうたい</rt></ruby>」の<ruby>安全確認<rt>あんぜんかくにん</rt></ruby>をしよう！', '第2回で学んだ「車椅子を止めた状態」の安全確認をしよう！')}</div>",
            unsafe_allow_html=True,
        )

        chk_brake = st.checkbox(lbl("左右（さゆう）の駐車（ちゅうしゃ）ブレーキをロックし、指差（ゆびさ）し確認（かくにん）した", "左右の駐車ブレーキをロックし、指差し確認した"))
        chk_foot = st.checkbox(lbl("フットサポートを跳（は）ね上（あ）げ、両足（りょうあし）の裏（うら）が床（ゆか）につく（足底接地：そくていせっち）", "フットサポートを跳ね上げ、両足の裏が床につく（足底接地）"))
        chk_pickup = st.checkbox(lbl("「物（もの）が落（お）ちても立（た）たないでください。私（わたし）が拾（ひろ）います」と事前（じぜん）に伝（つた）えた", "「物が落ちても立たないでください。私が拾います」と事前に伝えた"))
        chk_staff = st.checkbox(lbl("複数名（ふくすうめい）のスタッフで見守（みまも）る配置（はいち）にした", "複数名のスタッフで見守る配置にした"))

    with col2:
        st.markdown(
            f"<div class='section-heading'>{r('STEP 2：ルール<ruby>工夫<rt>くふう</rt></ruby>ワークシート', 'STEP 2：ルール工夫ワークシート')}</div>",
            unsafe_allow_html=True,
        )
        with st.form("form_lesson5"):
            sport_type = st.radio(
                lbl("選（えら）んだ種目（しゅもく）", "選んだ種目"),
                [lbl("風船（ふうせん）バレー", "風船バレー"), "ボッチャ"],
                horizontal=True,
            )
            target_user = st.selectbox(
                lbl("配慮（はいりょ）する対象者（たいしょうしゃ）", "配慮する対象者"),
                [
                    lbl("片麻痺（かたまひ：片手・片足が動きにくい方）", "片麻痺（片手・片足が動きにくい方）"),
                    lbl("車椅子（くるまいす）を使用（しよう）している方（かた）", "車椅子を使用している方"),
                    lbl("視力（しりょく）・聴力（ちょうりょく）が低下（ていか）している方（かた）", "視力・聴力が低下している方"),
                ],
            )
            difficulty_point = st.text_area(
                lbl("そのままのルールだと、どんなことが難（むずか）しいですか？", "そのままのルールだと、どんなことが難しいですか？"),
                placeholder="例：片手しか動かないと、風船を打ち返す前に落ちてしまう。",
                height=80,
            )
            rule_idea = st.text_area(
                lbl("全員（ぜんいん）が参加（さんか）できるための「ルール工夫（くふう）」", "全員が参加できるための「ルール工夫」"),
                placeholder="例：1回床にバウンドしてもOKにする。投げる距離を少し近くする。",
                height=90,
            )
            voice_phrase_5 = st.text_input(
                lbl("実際（じっさい）に使（つか）う「やさしい日本語（にほんご）」の声（こえ）かけ", "実際に使う「やさしい日本語」の声かけ"),
                placeholder="例：〇〇さん、座ったままで大丈夫ですよ！ゆっくり打ちましょう！",
            )
            submitted_5 = st.form_submit_button(lbl("第5回（だい5かい）の記録（きろく）を保存（ほぞん）する", "第5回の記録を保存する"), type="primary")

        if submitted_5:
            if not student_name.strip():
                st.warning(lbl("左（ひだり）のメニューで「氏名（なまえ）」を入力（にゅうりょく）してください。", "左のメニューで「氏名」を入力してください。"))
            else:
                record = {
                    "日時": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "回": "第5回（軽スポーツ）",
                    "クラス": class_name,
                    "班": group_no,
                    "学籍番号": student_id,
                    "氏名": student_name,
                    "安全チェック数": f"{sum([chk_brake, chk_foot, chk_pickup, chk_staff])}/4",
                    "種目・対象": f"{sport_type} / {target_user}",
                    "課題・確認点": difficulty_point,
                    "工夫・対応": rule_idea,
                    "声かけセリフ": voice_phrase_5,
                }
                st.session_state.submissions.append(record)
                st.success(lbl("✅ 第5回（だい5かい）のワークシートを保存（ほぞん）しました！「提出データ確認」ページからダウンロードできます。", "✅ 第5回のワークシートを保存しました！「提出データ確認」ページからダウンロードできます。"))


# ---------------------------------------------------------
# 第6回：認知的アクティビティ（脳トレ・クイズ）
# ---------------------------------------------------------
elif page == page_options[1]:
    st.markdown(
        f"""
        <div class="ruby-card">
        <strong>【{r('<ruby>第<rt>だい</rt></ruby>6<ruby>回<rt>かい</rt></ruby>のゴール', '第6回のゴール')}】</strong><br>
        {r('<ruby>正解<rt>せいかい</rt></ruby>することよりも、「<ruby>考<rt>かんが</rt></ruby>える<ruby>楽<rt>たの</rt></ruby>しさ」と「みんなでの<ruby>交流<rt>こうりゅう</rt></ruby>」を<ruby>大切<rt>たいせつ</rt></ruby>にします。<ruby>間違<rt>まちが</rt></ruby>えても<ruby>絶対<rt>ぜったい</rt></ruby>に<ruby>否定<rt>ひてい</rt></ruby>しません！', '正解することよりも、「考える楽しさ」と「みんなでの交流」を大切にします。間違えても絶対に否定しません！')}
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown(
            f"<div class='section-heading'>{r('STEP 1：ホワイトボード<ruby>活用<rt>かつよう</rt></ruby>チェック', 'STEP 1：ホワイトボード活用チェック')}</div>",
            unsafe_allow_html=True,
        )
        wb_size = st.checkbox(lbl("後（うし）ろの席（せき）からも読（よ）める「大（おお）きく太（ふと）い文字（もじ）」で書（か）いた", "後ろの席からも読める「大きく太い文字」で書いた"))
        wb_color = st.checkbox(lbl("高齢者（こうれいしゃ）が見（み）やすい色（いろ）（黒・赤など）を使（つか）った", "高齢者が見やすい色（黒・赤など）を使った"))
        wb_pos = st.checkbox(lbl("ボードを体（からだ）で隠（かく）さない「斜（なな）め前（まえ）」に立（た）った", "ボードを体で隠さない「斜め前」に立った"))

        st.markdown(
            f"""
            <div class="ng-card">
            <strong>❌ {r('NGな<ruby>返<rt>かえ</rt></ruby>し<ruby>方<rt>かた</rt></ruby>：', 'NGな返し方：')}</strong><br>
            {r('「ちがいます」「ブブー！」「ルール<ruby>違反<rt>いはん</rt></ruby>ですよ」', '「ちがいます」「ブブー！」「ルール違反ですよ」')}
            </div>
            <div class="ok-card">
            <strong>⭕ {r('<ruby>良<rt>よ</rt></ruby>い<ruby>返<rt>かえ</rt></ruby>し<ruby>方<rt>かた</rt></ruby>：', '良い返し方：')}</strong><br>
            {r('「<ruby>惜<rt>お</rt></ruby>しい！ナイスチャレンジ！」「みかんも<ruby>甘<rt>あま</rt></ruby>くて<ruby>美味<rt>おい</rt></ruby>しいですよね！」', '「惜しい！ナイスチャレンジ！」「みかんも甘くて美味しいですよね！」')}
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"<div class='section-heading'>{r('STEP 2：<ruby>肯定的<rt>こうていてき</rt></ruby>ファシリテーション<ruby>練習<rt>れんしゅう</rt></ruby>', 'STEP 2：肯定的ファシリテーション練習')}</div>",
            unsafe_allow_html=True,
        )
        with st.form("form_lesson6"):
            brain_type = st.radio(
                lbl("練習（れんしゅう）する脳（のう）トレ種目（しゅもく）", "練習する脳トレ種目"),
                [
                    lbl("言葉遊（ことばあそ）び（しりとり・連想：れんそう）", "言葉遊び（しりとり・連想）"),
                    lbl("計算（けいさん）ゲーム", "計算ゲーム"),
                    lbl("間違（まちが）い探（さが）し", "間違い探し"),
                ],
                horizontal=True,
            )
            case_scene = st.selectbox(
                lbl("練習（れんしゅう）する場面（ばめん）", "練習する場面"),
                [
                    lbl("場面（ばめん）A：しりとりで「りんご」の次（つぎ）に「みかん（ん）」と答（こた）えてしまった時（とき）", "場面A：しりとりで「りんご」の次に「みかん（ん）」と答えてしまった時"),
                    lbl("場面（ばめん）B：計算（けいさん）クイズで、正解（せいかい）とは違（ちが）う数字（すうじ）を元気（げんき）よく答（こた）えた時（とき）", "場面B：計算クイズで、正解とは違う数字を元気よく答えた時"),
                    lbl("場面（ばめん）C：問題（もんだい）が難（むずか）しくて、参加者全員（さんかしゃぜんいん）が黙（だま）ってしまった時（とき）", "場面C：問題が難しくて、参加者全員が黙ってしまった時"),
                ],
            )
            positive_reply = st.text_area(
                lbl("あなたの「肯定的（こうていてき）な返（かえ）しセリフ」を作（つく）ろう", "あなたの「肯定的な返しセリフ」を作ろう"),
                placeholder="例：みかんも美味しいですよね！では「か」から始まる言葉を探してみましょう！",
                height=90,
            )
            hint_idea = st.text_area(
                lbl("難易度調整（なんいどちょうせい）のヒント・工夫（くふう）", "難易度調整のヒント・工夫"),
                placeholder="例：「赤くて丸い果物ですよ〜」と身振りをつけてヒントを出す。",
                height=80,
            )
            submitted_6 = st.form_submit_button(lbl("第6回（だい6かい）の記録（きろく）を保存（ほぞん）する", "第6回の記録を保存する"), type="primary")

        if submitted_6:
            if not student_name.strip():
                st.warning(lbl("左（ひだり）のメニューで「氏名（なまえ）」を入力（にゅうりょく）してください。", "左のメニューで「氏名」を入力してください。"))
            else:
                record = {
                    "日時": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "回": "第6回（脳トレ）",
                    "クラス": class_name,
                    "班": group_no,
                    "学籍番号": student_id,
                    "氏名": student_name,
                    "安全チェック数": f"WB {sum([wb_size, wb_color, wb_pos])}/3",
                    "種目・対象": f"{brain_type} / {case_scene}",
                    "課題・確認点": case_scene,
                    "工夫・対応": hint_idea,
                    "声かけセリフ": positive_reply,
                }
                st.session_state.submissions.append(record)
                st.success(lbl("✅ 第6回（だい6かい）のワークシートを保存（ほぞん）しました！「提出データ確認」ページからダウンロードできます。", "✅ 第6回のワークシートを保存しました！「提出データ確認」ページからダウンロードできます。"))


# ---------------------------------------------------------
# 提出データ確認・ダウンロード（教員確認画面含む）
# ---------------------------------------------------------
else:
    st.markdown(
        f"<div class='section-heading'>📋 {r('<ruby>入力<rt>にゅうりょく</rt></ruby>データ<ruby>確認<rt>かくにん</rt></ruby>＆ダウンロード', '入力データ確認＆ダウンロード')}</div>",
        unsafe_allow_html=True,
    )

    if not st.session_state.submissions:
        st.info(lbl("まだ保存（ほぞん）されたワークシート記録（きろく）はありません。第5回（だい5かい）・第6回（だい6かい）のページから入力（にゅうりょく）して保存（ほぞん）してください。", "まだ保存されたワークシート記録はありません。第5回・第6回のページから入力して保存してください。"))
    else:
        st.dataframe(st.session_state.submissions, use_container_width=True)

        # CSVエクスポート（Excel文字化け防止のため utf-8-sig）
        csv_buffer = io.StringIO()
        fieldnames = list(st.session_state.submissions[0].keys())
        writer = csv.DictWriter(csv_buffer, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(st.session_state.submissions)
        csv_bytes = csv_buffer.getvalue().encode("utf-8-sig")

        col_dl1, col_dl2 = st.columns(2)
        with col_dl1:
            st.download_button(
                label=lbl("📥 CSVファイルでダウンロード（Excel対応：たいおう）", "📥 CSVファイルでダウンロード（Excel対応）"),
                data=csv_bytes,
                file_name=f"activity_worksheet_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv",
            )
        with col_dl2:
            st.download_button(
                label="📥 JSONファイルでダウンロード",
                data=json.dumps(st.session_state.submissions, ensure_ascii=False, indent=2).encode("utf-8"),
                file_name=f"activity_worksheet_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                mime="application/json",
            )

    st.divider()
    with st.expander("🔐 教員用確認モード（PINコード：1234）"):
        pin = st.text_input("教員用PINコードを入力", type="password")
        if pin == "1234":
            st.success("教員モードでログインしました。")
            st.write("※ 実運用でクラス全員のデータをサーバー保存する場合は、Google Sheets連携（gspread）やSupabase等を接続すると永続化できます。")
            if st.button("全セッションデータをリセット"):
                st.session_state.submissions = []
                st.rerun()
        elif pin:
            st.error("PINコードが正しくありません。")
