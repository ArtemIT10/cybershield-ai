import streamlit as st
import tensorflow as tf
import numpy as np
from PIL import Image, ImageChops, ImageEnhance
import io
import re
import os
import gdown

st.set_page_config(
    page_title="КиберЩит AI 2.0 — Центр верификации",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0a0f1c 0%, #11192c 50%, #0d1322 100%);
        color: #e2e8f0;
    }
    h1, h2, h3 {
        color: #38bdf8 !important;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }
    div[data-testid="stMetric"] {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
    }
    div[data-testid="stMetricValue"] {
        color: #38bdf8 !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(15, 23, 42, 0.6);
        padding: 8px;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        color: #94a3b8;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: rgba(56, 189, 248, 0.2) !important;
        color: #38bdf8 !important;
        border: 1px solid rgba(56, 189, 248, 0.4);
    }
    .stButton > button {
        background: linear-gradient(90deg, #0284c7 0%, #2563eb 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.2rem;
        font-weight: 600;
    }
    section[data-testid="stSidebar"] {
        background-color: #090d16;
        border-right: 1px solid rgba(56, 189, 248, 0.15);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_ai_model():
    model_path = 'ai_detector_model.h5'
    if not os.path.exists(model_path):
        file_id = '1a2E928uuyZ67U2LW17aXL9n1lc5c9TO_'
        gdown.download(id=file_id, output=model_path, quiet=False)
    return tf.keras.models.load_model(model_path)

model = None
model_status = "🟢 Активна (CNN CIFAKE 82.4%)"
try:
    with st.spinner("Инициализация нейросетевого ядра..."):
        model = load_ai_model()
except Exception as e:
    model_status = f"🔴 Ошибка: {e}"

with st.sidebar:
    st.markdown("## 🛡️ КиберЩит AI `v2.0`")
    st.caption("Платформа цифровой криминалистики и защиты от киберугроз")
    st.divider()
    st.markdown(f"**Статус нейросети:**\n{model_status}")
    st.markdown("**Модули системы:**\n- CNN (TensorFlow / Keras)\n- ELA (Error Level Analysis)\n- Семантический антифишинг 2.0\n- Интерактивный КиберКонсультант")
    st.divider()
    st.info("💡 **Совет:** Для поиска фотошопа (ELA) загружайте оригинальные `.jpg` до сжатия в мессенджерах.")

st.markdown("# 🛡️ КиберЩит AI: Центр верификации контента")
st.markdown("Комплексный анализ изображений на ИИ-генерацию, следы монтажа, фишинговые атаки и цифровая помощь.")
def perform_ela(image, quality=90):
    temp_buffer = io.BytesIO()
    image.convert('RGB').save(temp_buffer, 'JPEG', quality=quality)
    temp_buffer.seek(0)
    compressed_image = Image.open(temp_buffer)
    ela_image = ImageChops.difference(image.convert('RGB'), compressed_image)
    extrema = ela_image.getextrema()
    max_diff = max([ex[1] for ex in extrema])
    if max_diff == 0:
        max_diff = 1
    scale = 255.0 / max_diff
    return ImageEnhance.Brightness(ela_image).enhance(scale)

def analyze_phishing(text):
    t = text.lower()
    score = 0
    findings = []

    if "http://" in t:
        score += 30
        findings.append("🔓 **Незащищённый протокол HTTP:** данные передаются без шифрования.")
    if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', t):
        score += 45
        findings.append("🌐 **Прямой IP-адрес вместо домена:** признак фишингового сервера.")

    authorities = ["госуслуг", "фсб", "мвд", "полиц", "налогов", "цб", "сбер", "тинькофф", "т-банк", "втб", "оператор", "поддержк", "почт", "сдэк"]
    found_auth = [w for w in authorities if w in t]
    if found_auth:
        score += 35
        findings.append(f"🏛️ **Маскировка под ведомство или сервис:** `{', '.join(found_auth)}`.")

    secrets = ["код", "смс", "парол", "пин", "cvv", "цифр", "продиктуй", "назовит", "сообщит", "подтверд", "введит"]
    found_secrets = [w for w in secrets if w in t]
    if found_secrets:
        score += 40
        findings.append(f"🔑 **Попытка выманить секретные данные:** `{', '.join(found_secrets)}`.")

    pressure = ["потерян", "навсегда", "заблокир", "взлом", "списан", "кредит", "штраф", "срочно", "истека", "подозрительн", "оформлен"]
    found_pressure = [w for w in pressure if w in t]
    if found_pressure:
        score += 30
        findings.append(f"⏰ **Психологическое давление и срочность:** `{', '.join(found_pressure)}`.")

    if found_auth and found_secrets:
        score += 25
        findings.append("🚨 **Критическая связка социальной инженерии:** «Представитель организации + Запрос кода/пароля».")

    return min(score, 100), findings

def get_cyber_assistant_reply(prompt):
    q = prompt.lower()
    if any(w in q for w in ["назвал код", "сообщил код", "продиктовал", "перешел по ссылке", "ввел пароль", "взломали"]):
        return (
            "🚨 **Экстренный план действий:**\n"
            "1. **Позвони в банк** по номеру на обороте карты и заблокируй счета.\n"
            "2. **Зайди на Госуслуги** через официальное приложение, смени пароль и проверь разделы *«Действия в системе»* и *«Заявления»*.\n"
            "3. **Заверши чужие сеансы** в Telegram (*Настройки -> Устройства*) и включи двухфакторную защиту (2FA)."
        )
    elif any(w in q for w in ["дипфейк", "deepfake", "нейросет", "ии", "фейк", "поддел"]):
        return (
            "🔍 **Как распознать дипфейк и ИИ-генерацию:**\n"
            "- Обращай внимание на пальцы, симметрию серёжек/очков, зрачки и размытый текст на фоне.\n"
            "- Загрузи изображение в первую вкладку **«КиберЩит AI»**, чтобы проверить пиксельные артефакты нейросетью и карту сжатия ELA."
        )
    elif any(w in q for w in ["парол", "защит", "аккаунт", "2fa", "двухфактор"]):
        return (
            "🔐 **Базовые правила защиты аккаунтов:**\n"
            "1. Включи **двухфакторную аутентификацию (2FA)** и облачный пароль в мессенджерах.\n"
            "2. Используй сложные уникальные пароли от 12 символов для каждого сервиса."
        )
    elif any(w in q for w in ["госуслуг", "мошенник", "фишинг", "звон", "оператор", "полиц"]):
        return (
            "🛡️ **Запомни главное правило:**\n"
            "Настоящие сотрудники **Госуслуг, банков, МВД и операторов связи** никогда не спрашивают коды из СМС/почты. Сразу клади трубку или проверь текст сообщения во второй вкладке **«Умный Антифишинг 2.0»**."
        )
    else:
        return (
            "🤖 Я **КиберКонсультант AI**. Спроси меня:\n"
            "- *«Что делать, если случайно назвал код мошенникам?»*\n"
            "- *«Как отличить картинку нейросети от реального фото?»*\n"
            "- *«Как надёжно защитить аккаунт от взлома?»*"
        )
tab1, tab2, tab3 = st.tabs([
    "🖼️ Экспертиза изображений (ИИ + ELA)",
    "🕵️ Умный Антифишинг 2.0",
    "🤖 КиберКонсультант AI"
])

with tab1:
    st.subheader("Комплексная криминалистическая проверка изображений")
    uploaded_file = st.file_uploader("Перетащите или выберите изображение (JPG, PNG, WEBP)", type=["jpg", "jpeg", "png", "webp"])
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        ela_res = perform_ela(image)
        img_resized = image.convert('RGB').resize((64, 64))
        img_array = tf.expand_dims(tf.keras.utils.img_to_array(img_resized), 0)
        prediction = model.predict(img_array)[0][0]
        real_prob = float(prediction) * 100
        fake_prob = (1.0 - float(prediction)) * 100
        exif_data = image.getexif()

        m1, m2, m3 = st.columns(3)
        m1.metric("Вероятность ИИ-генерации", f"{fake_prob:.1f}%", delta="Высокий риск" if fake_prob > 50 else "В норме", delta_color="inverse")
        m2.metric("Вероятность оригинала", f"{real_prob:.1f}%")
        m3.metric("EXIF-метаданные", f"{len(exif_data)} тегов" if exif_data else "Отсутствуют")
        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            st.image(image, caption="Исходное изображение", use_container_width=True)
        with col2:
            st.image(ela_res, caption="Тепловая ELA-карта (анализ сжатия)", use_container_width=True)

        if fake_prob > 50:
            st.error(f"⚠️ **ВЕРДИКТ: Обнаружены признаки генерации нейросетью ({fake_prob:.1f}%)!**")
        else:
            st.success(f"✅ **ВЕРДИКТ: Изображение соответствует характеристикам реального снимка ({real_prob:.1f}%).**")
        st.progress(int(fake_prob))

with tab2:
    st.subheader("Семантический анализатор сообщений, звонков и ссылок")
    c1, c2 = st.columns(2)
    if c1.button("📋 Тест: «Сотрудник Госуслуг»"):
        st.session_state["phish_input"] = "Привет! Я сотрудник Госуслуг, мне нужно узнать ваш код который пришёл вам на почту, назовите его пожалуйста. Мне это нужно чтобы обновить систему, иначе ваши данные могут быть потеряны навсегда!"
    if c2.button("📋 Тест: «Фишинговая ссылка»"):
        st.session_state["phish_input"] = "Срочно! Ваша карта Сбербанка заблокирована. Подтвердите данные по ссылке http://192.168.0.1"

    user_text = st.text_area("Вставьте подозрительное сообщение или ссылку:", value=st.session_state.get("phish_input", ""), height=130)
    if st.button("🔍 Запустить глубокий анализ угроз"):
        if not user_text.strip():
            st.warning("Введите текст или ссылку для проверки.")
        else:
            risk_score, reasons = analyze_phishing(user_text)
            st.metric("Индекс киберугрозы", f"{risk_score} / 100", delta="Опасно" if risk_score >= 50 else "Безопасно", delta_color="inverse")
            st.progress(risk_score)
            if risk_score >= 50:
                st.error(f"🚨 **КРИТИЧЕСКАЯ УГРОЗА ({risk_score}%):** Высокая вероятность мошенничества!")
            elif risk_score > 0:
                st.warning(f"⚠️ **ПОДОЗРИТЕЛЬНЫЙ КОНТЕНТ ({risk_score}%):** Обнаружены маркеры манипуляции.")
            else:
                st.success("✅ **УГРОЗ НЕ ОБНАРУЖЕНО (0%).**")
            for r in reasons:
                st.markdown(f"- {r}")

with tab3:
    st.subheader("🤖 Интерактивный ИИ-консультант по кибербезопасности")
    if "messages" not in st.session_state:
        st.session_state.messages = [{"role": "assistant", "content": "Привет! Я **КиберКонсультант AI**. Спроси, как защитить аккаунт, распознать дипфейк или что делать при атаке мошенников."}]
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    if prompt := st.chat_input("Напишите ваш вопрос..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        reply = get_cyber_assistant_reply(prompt)
        st.session_state.messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)
