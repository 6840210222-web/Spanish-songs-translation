import json
from google import genai
from google.genai import types
import pandas as pd
from pydantic import BaseModel, Field
import streamlit as st

st.set_page_config(page_title="Spanish Song Lyric Analyzer", layout="wide")
st.title("🎵 แอปแปลและวิเคราะห์ความหมายเพลงภาษาสเปน (Spanish Lyric Analyzer)")
st.markdown("**จัดทำโดย:** [รัชตะวัน พูลประสาท 6840210222]")
st.divider()


class LyricVocab(BaseModel):
    phrase: str = Field(description="คำศัพท์ สำนวน หรือคำสแลงที่พบในเนื้อเพลง")
    category: str = Field(
        description="ประเภท เช่น Slang (สแลง), Metaphor (คำเปรียบเปรย), Idiom (สำนวน), Vocab (คำศัพท์ทั่วไป)"
    )
    region_or_vibe: str = Field(
        description="แหล่งที่มาหรืออารมณ์คำ เช่น ภาษาสเปนทั่วไป, สแลงละตินอเมริกา, ภาษาพูดวัยรุ่น"
    )
    literal_meaning: str = Field(description="ความหมายตรงตัว (แปลตามตัวอักษร)")
    contextual_meaning: str = Field(
        description="ความหมายแฝงหรือความหมายจริงในบริบทของเพลงนี้"
    )


class SongAnalysis(BaseModel):
    song_mood_and_theme: str = Field(
        description="สรุปธีมหลัก อารมณ์ของเพลง และเรื่องราวที่ศิลปินต้องการสื่อ"
    )
    thai_translation: str = Field(
        description="คำแปลภาษาไทยที่สละสลวย สื่ออารมณ์เพลงได้ดี"
    )
    lyric_breakdown: list[LyricVocab] = Field(
        description="รายการคำสแลง สำนวน หรือคำศัพท์น่าสนใจจากเนื้อเพลง"
    )

try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    st.error("ไม่พบ GEMINI_API_KEY ใน Streamlit Secrets กรุณาตั้งค่าก่อนใช้งาน")
    st.stop()

col1, col2 = st.columns([2, 1])

with col1:
    lyrics_input = st.text_area(
        "วางท่อนเพลงภาษาสเปนที่ต้องการแปลและวิเคราะห์:",
        height=200,
        placeholder="ตัวอย่างท่อนเพลง:\nTú me dejaste caer, pero ella me levantó...\n(วางท่อนเพลงสเปนที่คุณสนใจที่นี่)",
    )

with col2:
    song_info = st.text_input(
        "ชื่อเพลง / ศิลปิน (ช่วยให้ AI เข้าใจบริบทแม่นยำขึ้น):",
        placeholder="เช่น Despacito - Luis Fonsi",
    )
    translation_tone = st.selectbox(
        "สไตล์การแปลภาษาไทย:",
        [
            "ภาษาสละสลวย/โรแมนติก (Poetic & Emotional)",
            "ภาษาวัยรุ่น/เข้าใจง่าย (Casual & Modern)",
            "แปลตรงความหมาย (Literal & Clear)",
        ],
    )


if st.button("แปลและเจาะลึกเนื้อเพลง", type="primary"):
    if not lyrics_input.strip():
        st.warning("กรุณาวางเนื้อเพลงภาษาสเปนก่อนกดปุ่มครับ")
    else:
        with st.spinner("กำลังตีความเนื้อเพลง แกะสแลง และวิเคราะห์อารมณ์เพลง..."):
            prompt = f"""
            คุณคือผู้เชี่ยวชาญด้านภาษาสเปน วัฒนธรรมดนตรีละติน/สเปน และนักแปลเพลงมืออาชีพ
            ข้อมูลเพลงเพิ่มเติม: {song_info if song_info else "ไม่ระบุ"}
            สไตล์การแปลที่ต้องการ: {translation_tone}

            จงวิเคราะห์เนื้อเพลงภาษาสเปนต่อไปนี้:
            1. สรุปอารมณ์และเรื่องราวของเพลง
            2. แปลเนื้อเพลงเป็นภาษาไทยให้เข้ากับสไตล์ที่เลือก
            3. สกัดคำสแลง (Slang) สำนวน (Idioms) หรือคำเปรียบเปรย (Metaphors) ที่น่าสนใจออกมาอธิบายเปรียบเทียบระหว่าง "ความหมายตรงตัว" กับ "ความหมายแฝงในเพลง"

            เนื้อเพลง:
            \"\"\"{lyrics_input}\"\"\"
            """

            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=SongAnalysis,
                        temperature=0.4,
                    ),
                )

                result = json.loads(response.text)

                # แสดงผลสรุปอารมณ์เพลงและคำแปล
                st.subheader("🎧 เรื่องราวและอารมณ์ของเพลง")
                st.info(result["song_mood_and_theme"])

                st.subheader("📝 คำแปลภาษาไทย")
                st.success(result["thai_translation"])

                # แสดงตาราง DataFrame เจาะลึกคำศัพท์และสแลง
                st.subheader("🔍 ตารางเจาะลึกคำสแลง สำนวน และความหมายแฝง")
                df = pd.DataFrame(result["lyric_breakdown"])
                df.columns = [
                    "คำศัพท์ / สำนวนในเพลง",
                    "ประเภท",
                    "ที่มา / สไตล์ภาษา",
                    "ความหมายตรงตัว",
                    "ความหมายแฝงในเพลง",
                ]

                st.dataframe(df, use_container_width=True, hide_index=True)

                # ปุ่มดาวน์โหลดไฟล์ CSV
                csv_data = df.to_csv(index=False).encode("utf-8-sig")
                st.download_button(
                    label="📥 ดาวน์โหลดตารางคำศัพท์จากเพลง (CSV)",
                    data=csv_data,
                    file_name="spanish_song_vocab.csv",
                    mime="text/csv",
                )

            except Exception as e:
                st.error(f"เกิดข้อผิดพลาด: {e}")
