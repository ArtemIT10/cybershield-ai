import streamlit as st
import tensorflow as tf
import numpy as np
from PIL import Image, ImageChops, ImageEnhance
import io
import re
import os
import gdown

st.set_page_config(
    page_title="КиберЩит AI 3.0 — Центр верификации",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Основной фон */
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
    }
    /* Исправление бейджа v3.0 (убираем белое на белом) */
    code {
        background-color: #1e293b !important;
        color: #38bdf8 !important;
        border: 1px solid #334155 !important;
        padding: 2px 8px !important;
        border-radius: 6px !important;
    }
    /* Карточки метрик */
    div[data-testid="stMetric"] {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 16px;
    }
    div[data-testid="stMetricLabel"] p {
        color: #94a3b8 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #38bdf8 !important;
    }
    /* Навигация */
    div[role="radiogroup"] {
        background-color: #1e293b;
        padding: 8px 12px;
        border-radius: 12px;
        border: 1px solid #334155;
        display: flex;
        flex-direction: row;
        gap: 16px;
    }
    /* Исправление кнопки Upload на первой странице */
    [data-testid="stFileUploader"] section {
        background-color: #1e293b !important;
        border: 1px dashed #38bdf8 !important;
        border-radius: 12px !important;
    }
    [data-testid="stFileUploader"] button {
        background-color: #0284c7 !important;
        color: #ffffff !important;
        border: none !important;
    }
    /* Поле ввода текста во вкладке Антифишинг — белое окно с чёрным текстом */
    textarea {
        background-color: #ffffff !important;
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        border: 2px solid #38bdf8 !important;
        border-radius: 10px !important;
        font-size: 1rem !important;
    }
    textarea::placeholder {
        color: #64748b !important;
        -webkit-text-fill-color: #64748b !important;
    }
    /* Нижняя строка ввода чата в стиле Gemini — чисто-белая капсула с чёрным текстом */
    [data-testid="stChatInput"] {
        background-color: #ffffff !important;
        border: 2px solid #cbd5e1 !important;
        border-radius: 24px !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4) !important;
    }
    [data-testid="stChatInput"] textarea {
        background-color: #ffffff !important;
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        border: none !important;
    }
    [data-testid="stChatInput"] button {
        background-color: #0284c7 !important;
        color: #ffffff !important;
        border-radius: 50% !important;
    }
    /* Сообщения в чате */
    [data-testid="stChatMessage"] {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 14px 18px;
        margin-bottom: 10px;
    }
    /* Обычные кнопки */
    .stButton > button {
        background-color: #0284c7;
        color: #ffffff !important;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.2rem;
        font-weight: 600;
    }
    .stButton > button:hover {
        background-color: #0369a1;
    }
    /* Боковая панель */
    section[data-testid="stSidebar"] {
        background-color: #060911;
        border-right: 1px solid #1e293b;
    }
    section[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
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
model_status = "Активна (CNN CIFAKE + Логический аудит)"
try:
    with st.spinner("Загрузка нейросетевого ядра..."):
        model = load_ai_model()
except Exception as e:
    model_status = f"Ошибка загрузки: {e}"

with st.sidebar:
    st.markdown("## 🛡️ КиберЩит AI `v3.0`")
    st.caption("Гибридная платформа верификации контента и киберзащиты")
    st.divider()
    st.markdown(f"**Статус ядра:**\n{model_status}")
    st.markdown("**Технологии версии 3.0:**\n- CNN-детектор пиксельных артефактов\n- Human-in-the-Loop логический аудит\n- Криминалистика сжатия (ELA)\n- Семантический антифишинг\n- Диалоговый КиберКонсультант")
    st.divider()
    st.caption("Совет: если нейросеть не заметила абстракцию на фото высокого разрешения (6 пальцев, невозможная геометрия), отметьте её в блоке логического аудита под снимком.")

st.markdown("# КиберЩит AI: Центр верификации контента")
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
        findings.append("**Незащищённый протокол HTTP:** данные передаются в открытом виде без шифрования.")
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
        findings.append(f"**Запрос конфиденциальных данных:** попытка выманить код подтверждения или пароль (`{', '.join(found_secrets)}`).")

    pressure = ["потерян", "навсегда", "заблокир", "взлом", "списан", "кредит", "штраф", "срочно", "истека", "подозрительн", "оформлен", "безопасн"]
    found_pressure = [w for w in pressure if w in t]
    if found_pressure:
        score += 30
        findings.append(f"**Психологическое давление:** нагнетание срочности или угроза потери данных (`{', '.join(found_pressure)}`).")

    if found_auth and found_secrets:
        score += 25
        findings.append("**Критическая комбинация социальной инженерии:** «Представитель организации + Запрос кода/доступа».")

    return min(score, 100), findings

def get_cyber_assistant_reply(prompt):
    q = prompt.lower().strip()

    # Живое приветствие и разговорные вопросы
    if any(w in q for w in ["привет", "здравствуй", "добрый день", "добрый вечер", "ку", "хай"]):
        return (
            "Привет! Я КиберКонсультант AI — твой цифровой напарник по безопасности. "
            "Я могу разобрать любое подозрительное сообщение, объяснить, как устроены современные атаки, "
            "помочь защитить аккаунты или подсказать, как поймать нейросеть на логических ошибках. О чём поговорим?"
        )

    if any(w in q for w in ["как дела", "кто ты", "что ты умеешь", "расскажи о себе", "чем поможешь"]):
        return (
            "Работаю на полную мощность! Я создан как интеллектуальный модуль платформы «КиберЩит AI». "
            "Вот в чём я особенно хорош:\n"
            "1. **Разбор сомнительных ситуаций:** просто вставь сюда странное сообщение или опиши звонок — я оценю риск и разложу уловки по полочкам.\n"
            "2. **Экстренная помощь:** если кто-то уже перешёл по фишинговой ссылке или назвал код, я дам пошаговый план спасения аккаунтов.\n"
            "3. **Киберграмотность:** объясню простыми словами про дипфейки, шифрование, защиту мессенджеров, игр и банковских карт."
        )

    if any(w in q for w in ["спасибо", "благодарю", "круто", "отлично", "помог"]):
        return "Всегда рад помочь! Если появятся новые вопросы по безопасности или захочешь проверить ещё один подозрительный текст — просто пиши."

    # Экстренные ситуации
    if any(w in q for w in ["назвал код", "сообщил код", "продиктовал", "перешел по ссылке", "ввел пароль", "взломали", "украли аккаунт", "попался"]):
        return (
            "Без паники, главное — действовать быстро. Вот точный план спасения:\n"
            "1. **Звонок в банк:** набери номер с обратной стороны карты и попроси временно заблокировать карты и доступ в онлайн-банк.\n"
            "2. **Проверка Госуслуг:** зайди через официальное приложение, смени пароль и открой разделы *«Действия в системе»* и *«Заявления»*, чтобы убедиться, что мошенники не подали заявку на кредит или выпуск электронной подписи.\n"
            "3. **Сброс чужих сеансов:** в Telegram (*Настройки -> Устройства*) и ВК (*Безопасность -> История активности*) нажми «Завершить все другие сеансы» и включи двухфакторную защиту.\n"
            "4. **Предупреди близких:** напиши друзьям и родным, чтобы не переводили деньги, если им напишут с твоего аккаунта."
        )

    # Автоматический скоринг подозрительного сообщения прямо в чате
    risk_score, reasons = analyze_phishing(prompt)
    if risk_score >= 45 or "http" in q:
        details = "\n".join([f"- {r}" for r in reasons]) if reasons else "- В тексте есть внешняя ссылка, домен которой нужно проверить перед переходом."
        return (
            f"Я прогнал это сообщение через семантический анализатор. **Индекс угрозы: {risk_score} из 100.**\n\n"
            f"**Что здесь настораживает:**\n{details}\n\n"
            "**Мой вердикт:** перед тобой классическая попытка социальной инженерии. Не отвечай отправителю, не переходи по ссылкам и никому не передавай коды подтверждения."
        )

    # Тематические ветки
    if any(w in q for w in ["пальц", "глаз", "абстракц", "логик", "ошиб", "почему нейросеть"]):
        return (
            "Отличный вопрос! Обычные свёрточные нейросети (CNN) смотрят на статистику пикселей и текстуры, "
            "но у них нет «здравого смысла» и знания анатомии или физики. Поэтому картинка высокого разрешения с шестью пальцами "
            "или бесконечной лестницей может показаться нейросети похожей на настоящее фото.\n\n"
            "Именно поэтому в **«КиберЩит AI 3.0»** мы объединили машинное зрение с **блоком логического аудита (Human-in-the-Loop)**: "
            "ты отмечаешь визуальные аномалии во вкладке экспертизы, и система объединяет оценку ИИ с логикой человека."
        )

    if any(w in q for w in ["телеграм", "telegram", "тг", "вк", "вконтакте", "проголосуй", "премиум"]):
        return (
            "В мессенджерах сейчас популярны две ловушки: *«Проголосуй за племянницу в конкурсе»* и *«Вам подарили Telegram Premium»*. "
            "Обе ведут на фейковую страницу входа, где воруют сессию.\n\n"
            "**Как защититься навсегда:** зайди в *Настройки -> Конфиденциальность -> Облачный пароль* и придумай дополнительный пароль. "
            "Даже если злоумышленник выманит код из СМС, без облачного пароля он не сможет войти в твой профиль."
        )

    if any(w in q for w in ["сим", "договор", "оператор", "мтс", "мегафон", "билайн", "теле2"]):
        return (
            "Запомни: договоры на сим-карты в России **бессрочные**, их никогда не продлевают по телефону. "
            "Когда звонит «оператор» и просит код из СМС для продления номера — на самом деле он пытается войти в твои Госуслуги "
            "или настроить переадресацию звонков и сообщений. Просто клади трубку."
        )

    if any(w in q for w in ["файл", "apk", "exe", "архив", "фото", "вирус", "троян"]):
        return (
            "Никогда не открывай файлы с расширением **`.apk`**, **`.exe`**, **`.bat`** или **`.scr`**, даже если их прислал знакомый "
            "с подписью *«Смотри, это ты на фото?»*. Настоящая фотография всегда заканчивается на `.jpg`, `.png` или `.webp`, "
            "а `.apk` — это установочный файл программы, который ворует пароли и СМС с телефона."
        )

    if any(w in q for w in ["вайфай", "wi-fi", "общественн", "кафе", "метро", "впн"]):
        return (
            "Открытый Wi-Fi в кафе, торговых центрах и транспорте удобен, но небезопасен: злоумышленник в той же сети может перехватить "
            "незашифрованный трафик или подменить страницу входа.\n"
            "- **Правило:** в общественных сетях не заходи в банковские приложения и не вводи пароли от важных аккаунтов (или используй мобильный интернет)."
        )

    if any(w in q for w in ["буллинг", "травл", "шантаж", "угроз", "вымога"]):
        return (
            "Если столкнулся с шантажом или травлей в сети:\n"
            "1. **Не вступай в спор и не плати вымогателям** — перевод денег только усилит давление.\n"
            "2. **Зафиксируй доказательства:** сделай скриншоты переписки, профиля и ID отправителя.\n"
            "3. **Заблокируй пользователя**, отправь жалобу в поддержку соцсети и обязательно расскажи родителям или школьному психологу."
        )

    if any(w in q for w in ["парол", "защит", "2fa", "двухфактор", "безопасност"]):
        return (
            "Три кита цифровой безопасности, которые отсекают 99% атак:\n"
            "1. **Двухфакторная аутентификация (2FA):** включи подтверждение входа везде (почта, соцсети, игры, Госуслуги).\n"
            "2. **Разные пароли:** не ставь один пароль на всё. Используй длинные фразы от 12 символов.\n"
            "3. **Холодная голова:** любая искусственная спешка (*«осталось 5 минут»*, *«аккаунт удалят»*) — верный знак манипуляции."
        )

    return (
        "Интересный запрос! Я могу разобрать его глубже, если уточнишь детали:\n"
        "- Если тебе прислали **текст или ссылку** — просто вставь их сюда целиком, и я посчитаю индекс угрозы;\n"
        "- Если интересует конкретная тема — спроси меня про **дипфейки и 6 пальцев**, **защиту Telegram/игр**, **опасные файлы .apk**, **общественный Wi-Fi** или **что делать при взломе**."
    )
# Переключатель вкладок (чтобы поле ввода чата было строго внизу экрана как в Gemini)
page = st.radio(
    "Навигация по модулям:",
    ["Экспертиза изображений (ИИ + Логика + ELA)", "Умный Антифишинг 3.0", "КиберКонсультант AI"],
    horizontal=True,
    label_visibility="collapsed"
)

st.divider()

# --- МОДУЛЬ 1: ЭКСПЕРТИЗА ИЗОБРАЖЕНИЙ ---
if page == "Экспертиза изображений (ИИ + Логика + ELA)":
    st.subheader("Гибридный анализ изображений (Нейросеть + Логический аудит + ELA)")
    uploaded_file = st.file_uploader("Выберите изображение для проверки (JPG, PNG, WEBP)", type=["jpg", "jpeg", "png", "webp"])
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        ela_res = perform_ela(image)
        img_resized = image.convert('RGB').resize((64, 64))
        img_array = tf.expand_dims(tf.keras.utils.img_to_array(img_resized), 0)
        
        prediction = model.predict(img_array)[0][0]
        cnn_fake_prob = (1.0 - float(prediction)) * 100
        exif_data = image.getexif()

        # Блок добавления "человеческой логики" (Human-in-the-Loop)
        st.markdown("### Логический аудит визуальных аномалий (Human-in-the-Loop)")
        st.caption("Отметьте очевидные для человека нарушения физики или анатомии, если нейросеть сбило с толку высокое разрешение снимка:")
        
        c_log1, c_log2, c_log3 = st.columns(3)
        anom_anatomy = c_log1.checkbox("Нарушение анатомии (6 пальцев, 3 глаза, кривые конечности)")
        anom_physics = c_log2.checkbox("Невозможная геометрия / физика (бесконечная лестница, тени)")
        anom_details = c_log3.checkbox("Искажённый текст на фоне / слияние объектов")

        logic_bonus = 0
        if anom_anatomy:
            logic_bonus += 65
        if anom_physics:
            logic_bonus += 65
        if anom_details:
            logic_bonus += 45

        final_fake_prob = min(cnn_fake_prob + logic_bonus, 99.8)
        final_real_prob = 100.0 - final_fake_prob

        st.divider()
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Оценка нейросети (CNN)", f"{cnn_fake_prob:.1f}%")
        m2.metric("Логическая поправка", f"+{logic_bonus}%" if logic_bonus > 0 else "0%")
        m3.metric("Итоговый риск ИИ", f"{final_fake_prob:.1f}%", delta="Синтетика" if final_fake_prob > 50 else "Оригинал", delta_color="inverse")
        m4.metric("EXIF-метаданные", f"{len(exif_data)} тегов" if exif_data else "Отсутствуют")

        col1, col2 = st.columns(2)
        with col1:
            st.image(image, caption="Исходное изображение", use_container_width=True)
        with col2:
            st.image(ela_res, caption="Тепловая ELA-карта (анализ сжатия)", use_container_width=True)

        if final_fake_prob > 50:
            st.error(f"**ИТОГОВЫЙ ВЕРДИКТ: Изображение сгенерировано ИИ или содержит синтетические аномалии ({final_fake_prob:.1f}%).**")
        else:
            st.success(f"**ИТОГОВЫЙ ВЕРДИКТ: Изображение соответствует реальному снимку ({final_real_prob:.1f}%).**")
        st.progress(int(final_fake_prob))

# --- МОДУЛЬ 2: УМНЫЙ АНТИФИШИНГ ---
elif page == "Умный Антифишинг 3.0":
    st.subheader("Семантический анализатор сообщений и ссылок")
    c1, c2 = st.columns(2)
    if c1.button("Тестовый пример: «Сотрудник Госуслуг»"):
        st.session_state["phish_input"] = "Привет! Я сотрудник Госуслуг, мне нужно узнать ваш код который пришёл вам на почту, назовите его пожалуйста. Мне это нужно чтобы обновить систему, иначе ваши данные могут быть потеряны навсегда!"
    if c2.button("Тестовый пример: «Фишинговая ссылка»"):
        st.session_state["phish_input"] = "Срочно! Ваша карта Сбербанка заблокирована. Подтвердите данные по ссылке http://192.168.0.1"

    user_text = st.text_area("Введите текст сообщения или ссылку (чёрный текст на белом фоне):", value=st.session_state.get("phish_input", ""), height=130)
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

# --- МОДУЛЬ 3: КИБЕРКОНСУЛЬТАНТ AI (КАК В GEMINI) ---
elif page == "КиберКонсультант AI":
    st.subheader("КиберКонсультант AI")
    st.caption("Задайте любой вопрос по кибербезопасности или вставьте сюда подозрительное сообщение для разбора.")
    
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Здравствуйте! Я КиберКонсультант AI. Опишите подозрительную ситуацию, вставьте сомнительный текст или задайте вопрос по цифровой безопасности."}
        ]
    
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Поле ввода находится вне колонок на основном уровне — всегда закреплено в самом низу экрана
    if prompt := st.chat_input("Спросите КиберКонсультанта..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        reply = get_cyber_assistant_reply(prompt)
        st.session_state.messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)
