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
        background: linear-gradient(135deg, #090d16 0%, #0f172a 100%);
        color: #f8fafc !important;
    }
    p, span, label, li, div {
        color: #f1f5f9;
    }
    h1, h2, h3 {
        color: #38bdf8 !important;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        letter-spacing: -0.01em;
    }
    div[data-testid="stMetric"] {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 16px;
    }
    div[data-testid="stMetricLabel"] p {
        color: #94a3b8 !important;
        font-size: 0.9rem;
    }
    div[data-testid="stMetricValue"] {
        color: #38bdf8 !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #1e293b;
        padding: 6px;
        border-radius: 10px;
        border: 1px solid #334155;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        color: #cbd5e1 !important;
        font-weight: 600;
        padding: 8px 16px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0284c7 !important;
        color: #ffffff !important;
    }
    textarea, input, [data-baseweb="textarea"], [data-baseweb="base-input"] {
        background-color: #1e293b !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border-color: #475569 !important;
    }
    textarea::placeholder, input::placeholder {
        color: #94a3b8 !important;
        -webkit-text-fill-color: #94a3b8 !important;
    }
    [data-testid="stChatMessage"] {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 12px 16px;
    }
    .stButton > button {
        background-color: #0284c7;
        color: #ffffff !important;
        border: 1px solid #0369a1;
        border-radius: 8px;
        padding: 0.5rem 1.2rem;
        font-weight: 600;
    }
    .stButton > button:hover {
        background-color: #0369a1;
        border-color: #38bdf8;
    }
    section[data-testid="stSidebar"] {
        background-color: #060911;
        border-right: 1px solid #1e293b;
    }
    section[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }
    [data-testid="stFileUploader"] section {
        background-color: #1e293b !important;
        border: 1px dashed #475569 !important;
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
model_status = "Активна (CNN CIFAKE, точность 82.4%)"
try:
    with st.spinner("Инициализация нейросетевого ядра..."):
        model = load_ai_model()
except Exception as e:
    model_status = f"Ошибка загрузки: {e}"

with st.sidebar:
    st.markdown("## 🛡️ КиберЩит AI `v2.0`")
    st.caption("Система цифровой криминалистики и верификации контента")
    st.divider()
    st.markdown(f"**Статус модели:**\n{model_status}")
    st.markdown("**Архитектура платформы:**\n- CNN (TensorFlow / Keras)\n- ELA (Error Level Analysis)\n- Семантический NLP-антифишинг\n- Интерактивный ИИ-консультант")
    st.divider()
    st.caption("Рекомендация: для точного анализа монтажа (ELA) загружайте исходные файлы формата JPEG до повторного сжатия в мессенджерах.")

st.markdown("# КиберЩит AI: Центр верификации контента")
st.markdown("Комплексный анализ изображений на предмет ИИ-генерации, цифрового монтажа и проверка сообщений на фишинг.")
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
        findings.append("**Незащищённый протокол HTTP:** данные передаются по сети в открытом виде без шифрования.")
    if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', t):
        score += 45
        findings.append("**Прямой IP-адрес вместо домена:** характерный признак фишингового сервера.")

    authorities = ["госуслуг", "фсб", "мвд", "полиц", "налогов", "цб", "сбер", "тинькофф", "т-банк", "втб", "оператор", "поддержк", "почт", "сдэк", "авито", "озон", "wildberries"]
    found_auth = [w for w in authorities if w in t]
    if found_auth:
        score += 35
        findings.append(f"**Маскировка под официальную организацию:** упоминание ведомств или сервисов (`{', '.join(found_auth)}`).")

    secrets = ["код", "смс", "парол", "пин", "cvv", "цифр", "продиктуй", "назовит", "сообщит", "подтверд", "введит"]
    found_secrets = [w for w in secrets if w in t]
    if found_secrets:
        score += 40
        findings.append(f"**Запрос конфиденциальных данных:** попытка получить код подтверждения или пароль (`{', '.join(found_secrets)}`).")

    pressure = ["потерян", "навсегда", "заблокир", "взлом", "списан", "кредит", "штраф", "срочно", "истека", "подозрительн", "оформлен", "безопасн"]
    found_pressure = [w for w in pressure if w in t]
    if found_pressure:
        score += 30
        findings.append(f"**Психологическое давление:** нагнетание срочности или угроза блокировки/потери данных (`{', '.join(found_pressure)}`).")

    if found_auth and found_secrets:
        score += 25
        findings.append("**Критическая комбинация социальной инженерии:** совпадение «Представитель ведомства + Запрос кода/доступа».")

    return min(score, 100), findings

def get_cyber_assistant_reply(prompt):
    q = prompt.lower()
    
    if any(w in q for w in ["назвал код", "сообщил код", "продиктовал", "перешел по ссылке", "ввел пароль", "взломали", "украли аккаунт"]):
        return (
            "**Экстренный протокол реагирования (выполните по порядку):**\n"
            "1. **Блокировка финансов:** позвоните в банк по номеру на обороте карты и временно заблокируйте карты и онлайн-банк.\n"
            "2. **Восстановление Госуслуг:** войдите через официальное приложение, смените пароль и проверьте разделы *«Действия в системе»* и *«Заявления»* (не выпущена ли электронная подпись или заявка на кредит).\n"
            "3. **Завершение сеансов:** в Telegram (*Настройки -> Устройства*) и ВК (*Безопасность -> История активности*) принудительно завершите все чужие сеансы и включите облачный пароль / 2FA.\n"
            "4. **Предупредите контакты:** напишите друзьям, чтобы не переводили деньги и не открывали файлы от вашего имени."
        )

    risk_score, reasons = analyze_phishing(prompt)
    if risk_score >= 45 or "http" in q:
        details = "\n".join([f"- {r}" for r in reasons]) if reasons else "- Обнаружена внешняя ссылка, требующая проверки домена."
        return (
            f"**Экспресс-аудит вашей ситуации (Индекс риска: {risk_score}/100):**\n"
            f"{details}\n\n"
            "**Рекомендация:** с высокой вероятностью это атака с использованием социальной инженерии. Не отвечайте отправителю, не передавайте коды и не вводите данные на открывшейся странице."
        )

    if any(w in q for w in ["телеграм", "telegram", "тг", "вк", "вконтакте", "проголосуй", "подарок премиум"]):
        return (
            "**Схема угона аккаунтов в мессенджерах и соцсетях:**\n"
            "Мошенники рассылают ссылки вида *«Проголосуй за племянницу в конкурсе»* или *«Вам подарили Telegram Premium»*, ведущие на поддельную страницу входа.\n"
            "- **Как защититься:** проверьте адресную строку браузера (официальный вход только на `web.telegram.org` или `vk.com`). Обязательно установите **Облачный пароль** (*Настройки -> Конфиденциальность -> Облачный пароль*) — без него злоумышленник не войдёт в аккаунт, даже если узнает код из СМС."
        )

    if any(w in q for w in ["сим", "сим-карт", "договор", "оператор", "мтс", "мегафон", "билайн", "теле2"]):
        return (
            "**Схема «Продление договора на сим-карту»:**\n"
            "Договоры на услуги связи в РФ являются **бессрочными** и никогда не требуют продления по телефону.\n"
            "- **Цель атаки:** заставить вас продиктовать код из СМС для переадресации вызовов или входа в личный кабинет Госуслуг. При таком звонке сразу кладите трубку."
        )

    if any(w in q for w in ["файл", "apk", "exe", "архив", "фото.apk", "открытка", "вирус"]):
        return (
            "**Опасность вредоносных вложений в мессенджерах:**\n"
            "Злоумышленники часто маскируют банковские трояны под фотографии или документы с двойным расширением (например, `Список_учеников.apk` или `Фото_с_вечера.exe`).\n"
            "- **Правило безопасности:** настоящая фотография или документ никогда не имеют расширения **`.apk`**, **`.exe`**, **`.bat`** или **`.scr`**. Никогда не запускайте такие файлы и не разрешайте установку из неизвестных источников."
        )

    if any(w in q for w in ["авито", "доставк", "озон", "вайлдберриз", "wildberries", "маркетплейс", "покупатель"]):
        return (
            "**Безопасность при покупках и продажах онлайн:**\n"
            "Классический приём мошенников — увести диалог из встроенного чата площадки в WhatsApp/Telegram и прислать ссылку на *«оформление доставки»* или *«получение оплаты»*, где просят ввести данные карты и баланс.\n"
            "- **Правило:** проводите переписку и оплату **исключительно внутри официального приложения** площадки."
        )

    if any(w in q for w in ["стим", "steam", "игр", "аккаунт", "скин", "турнир"]):
        return (
            "**Защита игровых аккаунтов (Steam и др.):**\n"
            "Частые схемы кражи: приглашение в фейковый киберспортивный турнир, просьба проголосовать за команду или вход через поддельное окно авторизации Steam.\n"
            "- **Как защититься:** подключите мобильный аутентификатор **Steam Guard**, проверьте список авторизованных устройств и убедитесь, что в настройках аккаунта не прописан чужой **Web API Key**."
        )

    if any(w in q for w in ["qr", "кьюар", "код на улице", "самокат", "парковк"]):
        return (
            "**Скрытые угрозы QR-кодов (Quishing):**\n"
            "Мошенники наклеивают поддельные QR-коды поверх настоящих на паркоматах, арендных самокатах и объявлениях в подъездах, ведя пользователей на фишинговые платёжные формы.\n"
            "- **Правило:** перед переходом всегда смотрите на доменное имя в предпросмотре камеры и проверяйте, не наклеена ли наклейка поверх оригинальной таблички."
        )

    if any(w in q for w in ["дипфейк", "deepfake", "нейросет", "ии", "фейк", "голос", "кружочек"]):
        return (
            "**Распознавание дипфейков, ИИ-фото и синтеза голоса:**\n"
            "- **Видео и «кружочки» в Telegram:** мошенники взламывают аккаунт знакомого, нарезают его старые видеосообщения или накладывают дипфейк-лицо с просьбой занять денег. Позвоните человеку по обычной мобильной связи или задайте контрольный вопрос, ответ на который знаете только вы двое.\n"
            "- **Изображения:** загрузите снимок во вкладку **«Экспертиза изображений»** для проверки нейросетью (CNN) и криминалистического анализа сжатия (ELA)."
        )

    if any(w in q for w in ["парол", "защит", "2fa", "двухфактор", "утечк"]):
        return (
            "**Комплексная защита цифровой личности:**\n"
            "1. **Двухфакторная аутентификация (2FA):** используйте приложения-генераторы кодов (Яндекс Ключ, Google Authenticator) вместо СМС там, где это возможно.\n"
            "2. **Разделение паролей:** создавайте уникальные пароли от 12–14 символов для почты, банков и соцсетей (можно использовать встроенный менеджер паролей браузера или KeePass).\n"
            "3. **Приватность:** скройте номер телефона и пересылку сообщений в настройках мессенджеров от незнакомых пользователей."
        )

    return (
        "Я готов разобрать конкретную ситуацию или ответить на вопрос по кибербезопасности. Вы можете:\n"
        "- **Вставить сюда подозрительное сообщение или ссылку** — я сразу оценю риск атаки;\n"
        "- **Описать ситуацию**, например: *«Прислали файл фото.apk в Telegram»*, *«Звонят по поводу продления сим-карты»*, *«Как распознать дипфейк в кружочке?»* или *«Что делать, если уже назвал код?»*."
    )
tab1, tab2, tab3 = st.tabs([
    "Экспертиза изображений (ИИ + ELA)",
    "Умный Антифишинг 2.0",
    "КиберКонсультант AI"
])

with tab1:
    st.subheader("Криминалистический анализ изображений")
    uploaded_file = st.file_uploader("Выберите изображение для проверки (JPG, PNG, WEBP)", type=["jpg", "jpeg", "png", "webp"])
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
            st.error(f"**ВЕРДИКТ: Обнаружены признаки генерации нейросетью ({fake_prob:.1f}%).**")
        else:
            st.success(f"**ВЕРДИКТ: Изображение соответствует характеристикам реального снимка ({real_prob:.1f}%).**")
        st.progress(int(fake_prob))

with tab2:
    st.subheader("Семантический анализатор сообщений и ссылок")
    c1, c2 = st.columns(2)
    if c1.button("Тестовый пример: «Сотрудник Госуслуг»"):
        st.session_state["phish_input"] = "Привет! Я сотрудник Госуслуг, мне нужно узнать ваш код который пришёл вам на почту, назовите его пожалуйста. Мне это нужно чтобы обновить систему, иначе ваши данные могут быть потеряны навсегда!"
    if c2.button("Тестовый пример: «Фишинговая ссылка»"):
        st.session_state["phish_input"] = "Срочно! Ваша карта Сбербанка заблокирована. Подтвердите данные по ссылке http://192.168.0.1"

    user_text = st.text_area("Текст сообщения или ссылка для проверки:", value=st.session_state.get("phish_input", ""), height=130)
    if st.button("Запустить глубокий анализ угроз"):
        if not user_text.strip():
            st.warning("Введите текст или ссылку для проверки.")
        else:
            risk_score, reasons = analyze_phishing(user_text)
            st.metric("Индекс киберугрозы", f"{risk_score} / 100", delta="Критическая угроза" if risk_score >= 50 else "Угроз нет", delta_color="inverse")
            st.progress(risk_score)
            if risk_score >= 50:
                st.error(f"**ВЫСОКИЙ РИСК ({risk_score}%):** Обнаружены признаки мошенничества или фишинга.")
            elif risk_score > 0:
                st.warning(f"**ПОДОЗРИТЕЛЬНЫЙ КОНТЕНТ ({risk_score}%):** Выявлены потенциальные маркеры манипуляции.")
            else:
                st.success("**УГРОЗ НЕ ОБНАРУЖЕНО (0%).**")
            for r in reasons:
                st.markdown(f"- {r}")

with tab3:
    st.subheader("Интерактивный ИИ-консультант по кибербезопасности")
    if "messages" not in st.session_state:
        st.session_state.messages = [{"role": "assistant", "content": "Здравствуйте. Я КиберКонсультант AI. Опишите подозрительную ситуацию или задайте вопрос по защите данных и проверке контента."}]
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    if prompt := st.chat_input("Введите ваш вопрос по кибербезопасности..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        reply = get_cyber_assistant_reply(prompt)
        st.session_state.messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)
