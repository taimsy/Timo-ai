import streamlit as st
from groq import Groq
from gtts import gTTS
import base64
import io

# --- 1. إعدادات الواجهة الاحترافية ---
st.set_page_config(page_title="Timo AI v13.5 Platinum", page_icon="💎", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #f0f2f6; }
    .taim-title { color: #007bff; text-align: center; font-size: 45px; font-weight: bold; text-shadow: 1px 1px #ddd; }
    .dev-credit { text-align: center; color: #6c757d; font-style: italic; margin-bottom: 25px; }
    </style>
    """, unsafe_allow_html=True)

st.markdown('<h1 class="taim-title">Timo AI v13.5 Platinum</h1>', unsafe_allow_html=True)
st.markdown('<p class="dev-credit">Developed by: Taim Hawasly</p>', unsafe_allow_html=True)

# --- 2. المفتاح المباشر (بدون حماية لسهولة التشغيل) ---
# حطينا المفتاح هون مباشرة عشان تختفي الرسالة الحمراء فوراً
client = Groq(api_key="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")

# --- 3. لوحة التحكم الجانبية (الميزات اللي طلبته) ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/4712/4712035.png", width=100)
    st.title("Settings | الإعدادات")
    
    if st.button("🗑️ مسح المحادثة (Clear Chat)"):
        st.session_state.messages = []
        st.rerun() # إعادة تشغيل الصفحة لتنظيف المحادثة
        
    st.divider()
    is_muted = st.toggle("🔇 كتم الصوت (Mute)", value=False)
    
    lang_choice = st.radio("اللغة المستهدفة:", ["العربية", "English"])
    if lang_choice == "العربية":
        v_lang, v_tld = "ar", "com.sa"
    else:
        v_lang, v_tld = "en", "com"

# --- 4. الذاكرة والرسائل ---
if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# --- 5. محرك الصوت السريع (حل مشكلة WinError 32) ---
def play_audio(text):
    if is_muted: return 
    try:
        # استخدام الذاكرة لمنع تعليق البرنامج
        fp = io.BytesIO()
        tts = gTTS(text=text, lang=v_lang, tld=v_tld, slow=False)
        tts.write_to_fp(fp)
        b64 = base64.b64encode(fp.getvalue()).decode()
        st.markdown(f'<audio src="data:audio/mp3;base64,{b64}" autoplay style="display:none;"></audio>', unsafe_allow_html=True)
    except Exception:
        pass

# --- 6. معالجة الطلبات ---
if prompt := st.chat_input("تفضل يا تيم، أنا أسمعك..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        try:
            chat_completion = client.chat.completions.create(
                messages=[{"role": "system", "content": f"أنت Timo AI، المساعد الذكي الذي طوره تيم حواصلي. تجيب بذكاء ولطف بلغة {lang_choice}."}] + st.session_state.messages,
                model="llama-3.3-70b-versatile",
            )
            response_text = chat_completion.choices[0].message.content
            st.markdown(response_text)
            play_audio(response_text) # تشغيل الصوت تلقائياً
            st.session_state.messages.append({"role": "assistant", "content": response_text})
        except Exception as e:
            st.error(f"حدث خطأ: {e}")