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

# カスタムCSS（スマホ・タブレットでも見やすいカードデザイン＆ルビ表示）
st.markdown(
    """
    <style>
    .ruby-card {
        background-color: #f8fafc;
        border-left: 5px solid #2563eb;
        padding: 1rem 1.2rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        line-height: 2.2;
        font-size: 1.05rem;
    }
    .ng-card {
        background-color: #fef2f2;
        border-left: 5px solid #dc2626;
        padding: 0.9rem 1.1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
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
    .field-label {
        font-weight: 600;
        font-size: 0.95rem;
        margin-top: 0.5rem;
        margin-bottom: 0.15rem;
        line-height: 2.0;
    }
    .section-heading {
        font-size: 1.35rem;
        font-weight: 700;
        margin-top: 0.6rem;
        margin-bottom: 0.6rem;
        line-height: 2.0;
    }
    .chk-text {
        line-height: 2.0;
        padding-top: 0.1rem;
    }
    ruby rt {
        font-size: 0.62em;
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
    """サイドバーのルビ設定に応じてHTMLルビ付き文字列または通常文字列を返す"""
    return ruby_html if st.session_state.get("show_ruby", True) else plain_text


def ruby_checkbox(key: str, ruby_html: str, plain_text: str) -> bool:
    """チェックボックスの横にHTMLルビ付きテキストを表示する"""
    c_box, c_txt = st.columns([0.08, 0.92])
    with c_box:
        checked = st.checkbox("選択", key=key, label_visibility="collapsed")
    with c_txt:
        st.markdown(f'<div class="chk-text">{r(ruby_html, plain_text)}</div>', unsafe_allow_html=True)
    return checked


# ---------------------------------------------------------
# サイドバー：設定＆基本情報入力
# ---------------------------------------------------------
with st.sidebar:
    st.markdown(
        f'<h3>⚙️ {r("<ruby>設定<rt>せってい</rt></ruby>・メニュー", "設定・メニュー")}</h3>',
        unsafe_allow_html=True,
    )
    st.toggle("ふりがな（ルビ）を表示する", value=True, key="show_ruby")

    st.divider()
    st.markdown(
        f'<h4>{r("<ruby>学生<rt>がくせい</rt></ruby><ruby>情報<rt>じょうほう</rt></ruby>", "学生情報")}</h4>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="field-label">{r("クラス・<ruby>組<rt>くみ</rt></ruby>", "クラス・組")}</div>',
        unsafe_allow_html=True,
    )
    class_name = st.text_input("クラス・組", placeholder="例：1組", label_visibility="collapsed")

    st.markdown(
        f'<div class="field-label">{r("<ruby>班<rt>はん</rt></ruby>", "班")}</div>',
        unsafe_allow_html=True,
    )
    group_no = st.selectbox("班", ["1班", "2班", "3班", "4班", "5班", "6班"], label_visibility="collapsed")

    st.markdown(
        f'<div class="field-label">{r("<ruby>学籍番号<rt>がくせきばんごう</rt></ruby>", "学籍番号")}</div>',
        unsafe_allow_html=True,
    )
    student_id = st.text_input("学籍番号", placeholder="例：2026001", label_visibility="collapsed")

    st.markdown(
        f'<div class="field-label">{r("<ruby>氏名<rt>しめい</rt></ruby>", "氏名")}</div>',
        unsafe_allow_html=True,
    )
    student_name = st.text_input("氏名", placeholder="例：グエン・ミン", label_visibility="collapsed")

    st.divider()
    st.markdown(
        f'<div class="field-label">{r("<ruby>学習<rt>がくしゅう</rt></ruby>ページを<ruby>選<rt>えら</rt></ruby>ぶ", "学習ページを選ぶ")}</div>',
        unsafe_allow_html=True,
    )
    page = st.radio(
        "学習ページを選ぶ",
        [
            "第5回：軽スポーツ（風船バレー・ボッチャ）",
            "第6回：脳トレ・クイズ（ホワイトボード）",
            "提出データ確認・ダウンロード（教員用あり）",
        ],
        label_visibility="collapsed",
    )

# ヘッダー（unsafe_allow_html=True を指定）
st.markdown(
    f'<h2>🤝 {r("<ruby>介護<rt>かいご</rt></ruby>アクティビティ<ruby>演習<rt>えんしゅう</rt></ruby> ワークシート", "介護アクティビティ演習 ワークシート")}</h2>',
    unsafe_allow_html=True,
)
st.markdown(
    f'<p style="color:#64748b; font-size:0.92rem; line-height:2.0;">{r("<ruby>第<rt>だい</rt></ruby>5<ruby>回<rt>かい</rt></ruby>（<ruby>身体的<rt>しんたいてき</rt></ruby>アクティビティ②）・<ruby>第<rt>だい</rt></ruby>6<ruby>回<rt>かい</rt></ruby>（<ruby>認知的<rt>にんちてき</rt></ruby>アクティビティ） <ruby>実践記録<rt>じっせんきろく</rt></ruby>アプリ", "第5回（身体的アクティビティ②）・第6回（認知的アクティビティ） 実践記録アプリ")}</p>',
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# 第5回：身体的アクティビティ②（風船バレー・ボッチャ）
# ---------------------------------------------------------
if page.startswith("第5回"):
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
            f'<div class="section-heading">{r("STEP 1：<ruby>安全管理<rt>あんぜんかんり</rt></ruby>チェック", "STEP 1：安全管理チェック")}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div class="ruby-card" style="border-left-color:#0284c7; background-color:#f0f9ff;">
            {r('<ruby>第<rt>だい</rt></ruby>2<ruby>回<rt>かい</rt></ruby>で<ruby>学<rt>まな</rt></ruby>んだ「<ruby>車椅子<rt>くるまいす</rt></ruby>を<ruby>止<rt>と</rt></ruby>めた<ruby>状態<rt>じょうたい</rt></ruby>」の<ruby>安全確認<rt>あんぜんかくにん</rt></ruby>をしよう！', '第2回で学んだ「車椅子を止めた状態」の安全確認をしよう！')}
            </div>
            """,
            unsafe_allow_html=True,
        )

        chk_brake = ruby_checkbox(
            "chk_brake",
            '<ruby>左右<rt>さゆう</rt></ruby>の<ruby>駐車<rt>ちゅうしゃ</rt></ruby>ブレーキをロックし、<ruby>指差<rt>ゆびさ</rt></ruby>し<ruby>確認<rt>かくにん</rt></ruby>した',
            "左右の駐車ブレーキをロックし、指差し確認した",
        )
        chk_foot = ruby_checkbox(
            "chk_foot",
            'フットサポートを<ruby>跳<rt>は</rt></ruby>ね<ruby>上<rt>あ</rt></ruby>げ、<ruby>両足<rt>りょうあし</rt></ruby>の<ruby>裏<rt>うら</rt></ruby>が<ruby>床<rt>ゆか</rt></ruby>につく（<ruby>足底接地<rt>そくていせっち</rt></ruby>）',
            "フットサポートを跳ね上げ、両足の裏が床につく（足底接地）",
        )
        chk_pickup = ruby_checkbox(
            "chk_pickup",
            '「<ruby>物<rt>もの</rt></ruby>が<ruby>落<rt>お</rt></ruby>ちても<ruby>立<rt>た</rt></ruby>たないでください。<ruby>私<rt>わたし</rt></ruby>が<ruby>拾<rt>ひろ</rt></ruby>います」と<ruby>事前<rt>じぜん</rt></ruby>に<ruby>伝<rt>つた</rt></ruby>えた',
            "「物が落ちても立たないでください。私が拾います」と事前に伝えた",
        )
        chk_staff = ruby_checkbox(
            "chk_staff",
            '<ruby>複数名<rt>ふくすうめい</rt></ruby>のスタッフで<ruby>見守<rt>みまも</rt></ruby>る<ruby>配置<rt>はいち</rt></ruby>にした',
            "複数名のスタッフで見守る配置にした",
        )

    with col2:
        st.markdown(
            f'<div class="section-heading">{r("STEP 2：ルール<ruby>工夫<rt>くふう</rt></ruby>ワークシート", "STEP 2：ルール工夫ワークシート")}</div>',
            unsafe_allow_html=True,
        )
        with st.form("form_lesson5"):
            st.markdown(
                f'<div class="field-label">{r("<ruby>選<rt>えら</rt></ruby>んだ<ruby>種目<rt>しゅもく</rt></ruby>", "選んだ種目")}</div>',
                unsafe_allow_html=True,
            )
            sport_type = st.radio(
                "選んだ種目",
                ["風船バレー", "ボッチャ"],
                horizontal=True,
                label_visibility="collapsed",
            )

            st.markdown(
                f'<div class="field-label">{r("<ruby>配慮<rt>はいりょ</rt></ruby>する<ruby>対象者<rt>たいしょうしゃ</rt></ruby>", "配慮する対象者")}</div>',
                unsafe_allow_html=True,
            )
            target_user = st.selectbox(
                "配慮する対象者",
                [
                    "片麻痺（片手・片足が動きにくい方）",
                    "車椅子を使用している方",
                    "視力・聴力が低下している方",
                ],
                label_visibility="collapsed",
            )

            st.markdown(
                f'<div class="field-label">{r("そのままのルールだと、どんなことが<ruby>難<rt>むずか</rt></ruby>しいですか？", "そのままのルールだと、どんなことが難しいですか？")}</div>',
                unsafe_allow_html=True,
            )
            difficulty_point = st.text_area(
                "難しい点",
                placeholder="例：片手しか動かないと、風船を打ち返す前に落ちてしまう。",
                height=80,
                label_visibility="collapsed",
            )

            st.markdown(
                f'<div class="field-label">{r("<ruby>全員<rt>ぜんいん</rt></ruby>が<ruby>参加<rt>さんか</rt></ruby>できるための「ルール<ruby>工夫<rt>くふう</rt></ruby>」", "全員が参加できるための「ルール工夫」")}</div>',
                unsafe_allow_html=True,
            )
            rule_idea = st.text_area(
                "ルール工夫",
                placeholder="例：1回床にバウンドしてもOKにする。投げる距離を少し近くする。",
                height=90,
                label_visibility="collapsed",
            )

            st.markdown(
                f'<div class="field-label">{r("<ruby>実際<rt>じっさい</rt></ruby>に<ruby>使<rt>つか</rt></ruby>う「やさしい<ruby>日本語<rt>にほんご</rt></ruby>」の<ruby>声<rt>こえ</rt></ruby>かけ", "実際に使う「やさしい日本語」の声かけ")}</div>',
                unsafe_allow_html=True,
            )
            voice_phrase_5 = st.text_input(
                "声かけ",
                placeholder="例：〇〇さん、座ったままで大丈夫ですよ！ゆっくり打ちましょう！",
                label_visibility="collapsed",
            )
            submitted_5 = st.form_submit_button("第5回の記録を保存する", type="primary")

        if submitted_5:
            if not student_name.strip():
                st.warning("左のメニューで「氏名」を入力してください。")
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
                st.success("✅ 第5回のワークシートを保存しました！「提出データ確認」ページからダウンロードできます。")


# ---------------------------------------------------------
# 第6回：認知的アクティビティ（脳トレ・クイズ）
# ---------------------------------------------------------
elif page.startswith("第6回"):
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
            f'<div class="section-heading">{r("STEP 1：ホワイトボード<ruby>活用<rt>かつよう</rt></ruby>チェック", "STEP 1：ホワイトボード活用チェック")}</div>',
            unsafe_allow_html=True,
        )
        wb_size = ruby_checkbox(
            "wb_size",
            '<ruby>後<rt>うし</rt></ruby>ろの<ruby>席<rt>せき</rt></ruby>からも<ruby>読<rt>よ</rt></ruby>める「<ruby>大<rt>おお</rt></ruby>きく<ruby>太<rt>ふと</rt></ruby>い<ruby>文字<rt>もじ</rt></ruby>」で<ruby>書<rt>か</rt></ruby>いた',
            "後ろの席からも読める「大きく太い文字」で書いた",
        )
        wb_color = ruby_checkbox(
            "wb_color",
            '<ruby>高齢者<rt>こうれいしゃ</rt></ruby>が<ruby>見<rt>み</rt></ruby>やすい<ruby>色<rt>いろ</rt></ruby>（<ruby>黒<rt>くろ</rt></ruby>・<ruby>赤<rt>あか</rt></ruby>など）を<ruby>使<rt>つか</rt></ruby>った',
            "高齢者が見やすい色（黒・赤など）を使った",
        )
        wb_pos = ruby_checkbox(
            "wb_pos",
            'ボードを<ruby>体<rt>からだ</rt></ruby>で<ruby>隠<rt>かく</rt></ruby>さない「<ruby>斜<rt>なな</rt></ruby>め<ruby>前<rt>まえ</rt></ruby>」に<ruby>立<rt>た</rt></ruby>った',
            "ボードを体で隠さない「斜め前」に立った",
        )

        st.markdown(
            f"""
            <div class="ng-card">
            <strong>❌ {r('NGな<ruby>返<rt>かえ</rt></ruby>し<ruby>方<rt>かた</rt></ruby>', 'NGな返し方')}：</strong><br>
            {r('「ちがいます」「ブブー！」「ルール<ruby>違反<rt>いはん</rt></ruby>ですよ」', '「ちがいます」「ブブー！」「ルール違反ですよ」')}
            </div>
            <div class="ok-card">
            <strong>⭕ {r('<ruby>良<rt>よ</rt></ruby>い<ruby>返<rt>かえ</rt></ruby>し<ruby>方<rt>かた</rt></ruby>', '良い返し方')}：</strong><br>
            {r('「<ruby>惜<rt>お</rt></ruby>しい！ナイスチャレンジ！」「みかんも<ruby>甘<rt>あま</rt></ruby>くて<ruby>美味<rt>おい</rt></ruby>しいですよね！」', '「惜しい！ナイスチャレンジ！」「みかんも甘くて美味しいですよね！」')}
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f'<div class="section-heading">{r("STEP 2：<ruby>肯定的<rt>こうていてき</rt></ruby>ファシリテーション<ruby>練習<rt>れんしゅう</rt></ruby>", "STEP 2：肯定的ファシリテーション練習")}</div>',
            unsafe_allow_html=True,
        )
        with st.form("form_lesson6"):
            st.markdown(
                f'<div class="field-label">{r("<ruby>練習<rt>れんしゅう</rt></ruby>する<ruby>脳<rt>のう</rt></ruby>トレ<ruby>種目<rt>しゅもく</rt></ruby>", "練習する脳トレ種目")}</div>',
                unsafe_allow_html=True,
            )
            brain_type = st.radio(
                "練習する脳トレ種目",
                ["言葉遊び（しりとり・連想）", "計算ゲーム", "間違い探し"],
                horizontal=True,
                label_visibility="collapsed",
            )

            st.markdown(
                f'<div class="field-label">{r("<ruby>練習<rt>れんしゅう</rt></ruby>する<ruby>場面<rt>ばめん</rt></ruby>", "練習する場面")}</div>',
                unsafe_allow_html=True,
            )
            case_scene = st.selectbox(
                "練習する場面",
                [
                    "場面A：しりとりで「りんご」の次に「みかん（ん）」と答えてしまった時",
                    "場面B：計算クイズで、正解とは違う数字を元気よく答えた時",
                    "場面C：問題が難しくて、参加者全員が黙ってしまった時",
                ],
                label_visibility="collapsed",
            )

            st.markdown(
                f'<div class="field-label">{r("あなたの「<ruby>肯定的<rt>こうていてき</rt></ruby>な<ruby>返<rt>かえ</rt></ruby>しセリフ」を<ruby>作<rt>つく</rt></ruby>ろう", "あなたの「肯定的な返しセリフ」を作ろう")}</div>',
                unsafe_allow_html=True,
            )
            positive_reply = st.text_area(
                "肯定的な返しセリフ",
                placeholder="例：みかんも美味しいですよね！では「か」から始まる言葉を探してみましょう！",
                height=90,
                label_visibility="collapsed",
            )

            st.markdown(
                f'<div class="field-label">{r("<ruby>難易度調整<rt>なんいどちょうせい</rt></ruby>のヒント・<ruby>工夫<rt>くふう</rt></ruby>", "難易度調整のヒント・工夫")}</div>',
                unsafe_allow_html=True,
            )
            hint_idea = st.text_area(
                "難易度調整のヒント・工夫",
                placeholder="例：「赤くて丸い果物ですよ〜」と身振りをつけてヒントを出す。",
                height=80,
                label_visibility="collapsed",
            )
            submitted_6 = st.form_submit_button("第6回の記録を保存する", type="primary")

        if submitted_6:
            if not student_name.strip():
                st.warning("左のメニューで「氏名」を入力してください。")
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
                st.success("✅ 第6回のワークシートを保存しました！「提出データ確認」ページからダウンロードできます。")


# ---------------------------------------------------------
# 提出データ確認・ダウンロード（教員確認画面含む）
# ---------------------------------------------------------
else:
    st.markdown(
        f'<div class="section-heading">📋 {r("<ruby>入力<rt>にゅうりょく</rt></ruby>データ<ruby>確認<rt>かくにん</rt></ruby>＆ダウンロード", "入力データ確認＆ダウンロード")}</div>',
        unsafe_allow_html=True,
    )

    if not st.session_state.submissions:
        st.info("まだ保存されたワークシート記録はありません。第5回・第6回のページから入力して保存してください。")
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
                label="📥 CSVファイルでダウンロード（Excel対応）",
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
