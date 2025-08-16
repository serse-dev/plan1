import streamlit as st
import pandas as pd
import os

csv_path = "csv_exports/Plan.csv"
criteria_path = "csv_exports/Үр дүнгийн шалгуур.csv"
shalg_path = "csv_exports/Шалгуур.csv"

st.set_page_config(page_title="Ээлжит хичээлийн төлөвлөлт", page_icon="📚", layout="wide")

st.title("📚 Ээлжит хичээлийн төлөвлөлт")
st.markdown("""
<style>
.card {
    background-color: #f9f9fc;
    border-radius: 10px;
    padding: 1.5em;
    margin-bottom: 1em;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}
.header {
    font-size: 1.2em;
    font-weight: bold;
    color: #3a3a7c;
}
.goal {
    background-color: #eaf6ff;
    border-radius: 8px;
    padding: 1em;
    margin-top: 0.5em;
    font-size: 1.1em;
}
.criteria {
    background-color: #fffbe6;
    border-radius: 8px;
    padding: 1em;
    margin-top: 0.5em;
    font-size: 1.05em;
}
.shalg {
    background-color: #e6fff2;
    border-radius: 8px;
    padding: 1em;
    margin-top: 0.5em;
    font-size: 1.05em;
}
.copy-box {
    background-color: #f0f0ff;
    border-radius: 8px;
    padding: 1em;
    margin-top: 1em;
    font-size: 1em;
    border: 1px dashed #3a3a7c;
}
</style>
""", unsafe_allow_html=True)

if not os.path.exists(csv_path):
    st.error(f"{csv_path} файл олдсонгүй.")
else:
    df = pd.read_csv(csv_path)
    df = df.rename(columns={
        "Судлагдахууны нэр": "Хичээлийн нэр",
        "Нэгжийн нэр": "Нэгж хичээл",
        "Ээлжит хичээл": "Ээлжит хичээл",
        "Ээлжит хичээлийн зорилго": "Ээлжит хичээлийн зорилго"
    })

    subjects = df["Хичээлийн нэр"].unique()
    subject = st.selectbox("Хичээлийн нэр сонгох", subjects)
    unit_df = df[df["Хичээлийн нэр"] == subject]
    units = unit_df["Нэгж хичээл"].unique()
    unit = st.selectbox("Нэгж хичээл сонгох", units)
    lesson_df = unit_df[unit_df["Нэгж хичээл"] == unit]
    lessons = lesson_df["Ээлжит хичээл"].unique()
    lesson = st.selectbox("Ээлжит хичээл сонгох", lessons)
    selected = lesson_df[lesson_df["Ээлжит хичээл"] == lesson]
    if selected.empty:
        st.warning("Тохирох ээлжит хичээл олдсонгүй.")
    else:
        selected = selected.iloc[0]

        # Шалгуур.csv файлаас тухайн ээлжит хичээлд тохирох суралцахуйн зорилт
        if os.path.exists(shalg_path):
            shalg_df = pd.read_csv(shalg_path)
            shalg_match = shalg_df[shalg_df["Ээлжит хичээл"] == lesson]
            shalg_text = "<br>".join(shalg_match["Суралцахуйн зорилт"].dropna().unique())
        else:
            shalg_text = "Шалгуур.csv файл олдсонгүй."

        st.markdown(f"""
        <div class="card">
            <div class="header">Хичээлийн нэр:</div>
            <div>{selected['Хичээлийн нэр']}</div>
            <div class="header">Нэгж хичээл:</div>
            <div>{selected['Нэгж хичээл']}</div>
            <div class="header">Ээлжит хичээл:</div>
            <div>{selected['Ээлжит хичээл']}</div>
            <div class="header">Суралцахуйн зорилт:</div>
            <div class="shalg">{shalg_text}</div>
            <div class="header">Ээлжит хичээлийн зорилго:</div>
            <div class="goal">{selected['Ээлжит хичээлийн зорилго']}</div>
        </div>
        """, unsafe_allow_html=True)

        # --- Prompt үүсгэх хэсэг ---
        st.markdown("#### 📋 Prompt үүсгэх")
        default_prompt = f"""
Та дараах мэдээлэл дээр тулгуурлан ээлжит хичээлийн дэлгэрэнгүй төлөвлөлт гарга:
- Хичээлийн нэр: {selected['Хичээлийн нэр']}
- Нэгж хичээл: {selected['Нэгж хичээл']}
- Ээлжит хичээл: {selected['Ээлжит хичээл']}
- Суралцахуйн зорилт: {shalg_text}
- Ээлжит хичээлийн зорилго: {selected['Ээлжит хичээлийн зорилго']}

Төлөвлөлтийн загвар:
1. Хичээлийн үе шат (Хугацаа, Багшийн үйл ажиллагаа, Сурагчийн үйл ажиллагаа)
2. Үнэлгээний нэгж, шалгуур
3. Дасгал, бодлого, даалгавар
4. Дүгнэлт, гэрийн даалгавар
"""
        # Нэмэлт талбар
        extra_text = st.text_area("Промтод нэмэх зүйлээ бичнэ үү", key="extra_prompt")
        prompt_full = default_prompt.strip() + "\n" + extra_text.strip() if extra_text else default_prompt.strip()

        # Prompt үүсгэх товч
        if st.button("Промт үүсгэх", key="make_prompt_btn"):
            st.session_state['show_prompt_copy'] = True

        # Prompt COPY хэсэг
        if st.session_state.get('show_prompt_copy', False):
            st.markdown(f"""
            <div class="copy-box">
            <b>Prompt:</b><br>
            <pre>{prompt_full}</pre>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("**Prompt-ыг COPY хийж дараах талбарт оруулна уу.**")
            if st.button("COPY", key="copy_btn"):
                st.session_state['show_prompt_copy'] = False
                st.session_state['show_plan_input'] = True

        # Prompt paste талбар
        if st.session_state.get('show_plan_input', False):
            st.markdown("#### 📝 Prompt-оор үүсгэсэн төлөвлөлтөө энд paste хийнэ үү:")
            user_plan = st.text_area("Төлөвлөлтөө энд paste хийнэ үү", height=200, key="plan_paste")
            if st.button("Төлөвлөгөөг харах", key="show_plan_btn") and user_plan:
                import re
                # Markdown хүснэгтүүдийг илрүүлж, баганын тоог автоматаар тодорхойлох
                tables = re.findall(r"((?:\|.*\|\n)+)", user_plan)
                if tables:
                    for table in tables:
                        lines = [line.strip() for line in table.strip().split("\n") if line.strip()]
                        if len(lines) < 2:
                            continue
                        header = [h.strip() for h in lines[0].split("|") if h.strip()]
                        data_rows = []
                        for row in lines[2:]:
                            cols = [c.strip() for c in row.split("|") if c.strip()]
                            if len(cols) == len(header):
                                data_rows.append(cols)
                        if data_rows:
                            df_plan = pd.DataFrame(data_rows, columns=header)
                            st.dataframe(df_plan, use_container_width=True, hide_index=True)
                        else:
                            st.markdown(f'<div class="copy-box">{table}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="copy-box">{user_plan}</div>', unsafe_allow_html=True)
                st.session_state['show_plan_input'] = False

        # Default хичээлийн үе шат
        lesson_stages = [
            {
                "Хугацаа": "5 мин",
                "Багшийн үйл ажиллагаа": "Сэдэв танилцуулах, анхаарал төвлөрүүлэх",
                "Сурагчийн үйл ажиллагаа": "Анхааралтай сонсох, асуултад хариулах"
            },
            {
                "Хугацаа": "15 мин",
                "Багшийн үйл ажиллагаа": "Шинэ мэдлэг тайлбарлах, жишээ үзүүлэх",
                "Сурагчийн үйл ажиллагаа": "Жишээг дагаж хийх, асуулт асуух"
            },
            {
                "Хугацаа": "15 мин",
                "Багшийн үйл ажиллагаа": "Дасгал ажил өгөх, хянах",
                "Сурагчийн үйл ажиллагаа": "Дасгал бодох, багт ажиллах"
            },
            {
                "Хугацаа": "5 мин",
                "Багшийн үйл ажиллагаа": "Дүгнэлт хийх, гэрийн даалгавар өгөх",
                "Сурагчийн үйл ажиллагаа": "Дүгнэлт хэлэх, гэрийн даалгавар авах"
            }
        ]
        stages_df = pd.DataFrame(lesson_stages)
        st.subheader("📝 Хичээлийн үе шат бүрээр төлөвлөлт")
        st.dataframe(stages_df, use_container_width=True, hide_index=True)