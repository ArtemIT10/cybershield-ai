import streamlit as st
import tensorflow as tf
import numpy as np
from PIL import Image, ImageChops, ImageEnhance
import io
import re
import os
import random
import gdown

st.set_page_config(
    page_title="КиберЩит AI 3.1 — Центр верификации",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(45deg, #050a18 0%, #0b1936 35%, #081229 70%, #10254a 100%) !important;
        color: #f8fafc !important;
    }
    p, span, label, li, div {
        color: #f1f5f9;
    }
    h1, h2, h3 {
        color: #38bdf8 !important;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }
    code {
        background-color: #162447 !important;
        color: #38bdf8 !important;
        border: 1px solid #38bdf8 !important;
        padding: 2px 8px !important;
        border-radius: 6px !important;
    }
    div[data-testid="stMetric"] {
        background: rgba(15, 28, 56, 0.85) !important;
        border: 1px solid rgba(56, 189, 248, 0.3) !important;
        border-radius: 12px !important;
        padding: 16px !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
    }
    div[data-testid="stMetricLabel"] p {
        color: #94a3b8 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #38bdf8 !important;
    }
    div[data-testid="stMetricDelta"] {
        background-color: rgba(30, 41, 59, 0.9) !important;
        padding: 2px 8px !important;
        border-radius: 6px !important;
    }
    div[role="radiogroup"] {
        background: rgba(15, 28, 56, 0.85);
        padding: 10px 14px;
        border-radius: 12px;
        border: 1px solid rgba(56, 189, 248, 0.3);
        display: flex;
        flex-direction: row;
        gap: 16px;
    }
    [data-testid="stFileUploader"] section {
        background: rgba(15, 28, 56, 0.85) !important;
        border: 1px dashed #38bdf8 !important;
        border-radius: 12px !important;
    }
    [data-testid="stFileUploader"] button {
        background-color: #0284c7 !important;
        color: #ffffff !important;
        border: none !important;
    }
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
    [data-testid="stChatInput"] {
        background-color: #ffffff !important;
        border: 2px solid #cbd5e1 !important;
        border-radius: 24px !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.45) !important;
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
    [data-testid="stChatMessage"] {
        background: rgba(15, 28, 56, 0.85) !important;
        border: 1px solid rgba(56, 189, 248, 0.25) !important;
        border-radius: 14px;
        padding: 14px 18px;
        margin-bottom: 10px;
    }
    .stButton > button {
        background: linear-gradient(90deg, #0284c7 0%, #1d4ed8 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.5rem 1.2rem !important;
        font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #040814 0%, #09132b 100%) !important;
        border-right: 1px solid rgba(56, 189, 248, 0.2);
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
    st.markdown("## 🛡️ КиберЩит AI `v3.1`")
    st.caption("Гибридная платформа верификации контента и киберзащиты")
    st.divider()
    st.markdown(f"**Статус ядра:**\n{model_status}")
    st.markdown("**Технологии версии 3.1:**\n- CNN-детектор пиксельных артефактов\n- Human-in-the-Loop логический аудит\n- Криминалистика сжатия (ELA)\n- Семантический антифишинг\n- Разговорный КиберКонсультант")
    st.divider()
    st.caption("Подсказка: если нейросеть оценила сюрреалистичный арт как реальное фото, отметьте аномалию в чекбоксах над карточками — система пересчитает вердикт.")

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

    if any(w in q for w in ["привет", "здравствуй", "добрый день", "добрый вечер", "ку", "хай", "даров"]):
        return random.choice([
            "Привет! Я КиберКонсультант AI. Готов разобрать любую подозрительную переписку, проверить ссылку или обсудить, как защититься от цифровых уловок. Что у тебя на повестке?",
            "Здравствуй! На связи центр поддержки «КиберЩит AI». Можешь вставить сюда странное сообщение от незнакомца или задать любой вопрос по кибербезопасности."
        ])

    if any(w in q for w in ["как дела", "как ты", "что нового", "настроение"]):
        return random.choice([
            "Всё отлично, нейросеть в тонусе, фильтры прогреты! Готов анализировать угрозы и отвечать на вопросы. А как твои дела?",
            "Работаю штатно, ни один фишинговый пакет мимо не прошёл! Чем могу помочь прямо сейчас?"
        ])

    if any(w in q for w in ["кто ты", "что ты умеешь", "расскажи о себе", "чем поможешь", "функционал"]):
        return (
            "Я встроенный ИИ-консультант платформы **«КиберЩит AI»**. Вот мои главные навыки:\n"
            "1. **Экспресс-проверка угроз:** просто вставь сюда подозрительное сообщение или ссылку — я оценю риск по 100-балльной шкале.\n"
            "2. **Антикризисный план:** подскажу точный порядок действий, если аккаунт пытаются взломать или код из СМС уже ушёл мошенникам.\n"
            "3. **Разбор технологий:** объясню, как работают дипфейки, нейросети, криминалистика JPEG (ELA), шифрование и защита игр/мессенджеров."
        )

    if any(w in q for w in ["спасибо", "благодарю", "круто", "отлично", "помог", "класс"]):
        return random.choice([
            "Всегда пожалуйста! Цифровая безопасность — штука важная, обращайся в любой момент.",
            "Рад был помочь! Если появятся новые вопросы или захочешь протестировать ещё какой-нибудь текст — я на связи."
        ])

    if any(w in q for w in ["назвал код", "сообщил код", "продиктовал", "перешел по ссылке", "ввел пароль", "взломали", "украли аккаунт", "попался"]):
        return (
            "Действуем спокойно и строго по шагам:\n"
            "1. **Блокировка карт:** позвони в банк по номеру с обратной стороны карты и заморозь счета.\n"
            "2. **Проверка Госуслуг:** зайди через официальное приложение, смени пароль и проверь разделы *«Действия в системе»* и *«Заявления»* (нет ли новых кредитных заявок или доверенностей).\n"
            "3. **Сброс сеансов:** в Telegram (*Настройки -> Устройства*) и ВК (*Безопасность -> История активности*) заверши все чужие сеансы и включи облачный пароль.\n"
            "4. **Предупреди друзей:** напиши близким, чтобы не переводили деньги по просьбам с твоего аккаунта."
        )

    risk_score, reasons = analyze_phishing(prompt)
    if risk_score >= 45 or "http" in q:
        details = "\n".join([f"- {r}" for r in reasons]) if reasons else "- Обнаружена внешняя ссылка, домен которой стоит проверить перед переходом."
        return (
            f"Я проанализировал это сообщение. **Индекс угрозы: {risk_score} из 100.**\n\n"
            f"**Выявленные признаки атаки:**\n{details}\n\n"
            "**Вывод:** это сценарий социальной инженерии. Не отвечай отправителю, не переходи по ссылке и не сообщай никаких цифр."
        )
    if any(w in q for w in ["пальц", "глаз", "абстракц", "логик", "ошиб", "почему нейросеть", "лестниц"]):
        return (
            "Свёрточная нейросеть (CNN) анализирует микротекстуры и частотный шум пикселей, но не обладает человеческим пониманием физики и анатомии. "
            "Поэтому сложный сюрреалистичный арт (например, бесконечную лестницу или 6 пальцев) она может принять за качественный снимок.\n\n"
            "Для этого в **«КиберЩит AI 3.1»** реализован гибридный подход **Human-in-the-Loop**: ты отмечаешь логическую аномалию в чекбоксе, "
            "и алгоритм корректирует итоговую вероятность синтетики."
        )

    if any(w in q for w in ["дроп", "легк", "заработ", "карт", "перевод", "подрост", "деньг"]):
        return (
            "**Осторожно: схемы с «лёгким заработком» и дропперством!**\n"
            "Мошенники часто предлагают подросткам и студентам деньги за оформление банковской карты или перевод чужих средств через свой счёт. "
            "Таких посредников называют **дропами** — за участие в обналичивании похищенных средств грозит блокировка всех счетов по 115-ФЗ и реальная уголовная ответственность. Никогда не передавай свои карты третьим лицам."
        )

    if any(w in q for w in ["телеграм", "telegram", "тг", "вк", "вконтакте", "проголосуй", "премиум"]):
        return (
            "Популярные уловки в мессенджерах: *«Проголосуй за племянницу»* или *«Подарок Telegram Premium»*. Обе ссылки ведут на поддельную страницу авторизации.\n"
            "**Главная защита:** включи **Облачный пароль** (*Настройки -> Конфиденциальность -> Облачный пароль*). Без него угонщик не сможет войти в аккаунт, даже если получит код из СМС."
        )

    if any(w in q for w in ["сим", "договор", "оператор", "мтс", "мегафон", "билайн", "теле2"]):
        return (
            "Договоры на услуги мобильной связи в России **бессрочные** и не требуют продления по телефону. "
            "Звонок от «оператора» с просьбой назвать код из СМС — это попытка перехватить доступ к Госуслугам или настроить переадресацию. Сразу завершай вызов."
        )

    if any(w in q for w in ["файл", "apk", "exe", "архив", "фото", "вирус", "троян"]):
        return (
            "Никогда не запускай файлы формата **`.apk`**, **`.exe`**, **`.bat`** или **`.scr`**, даже если они пришли от друга с подписью *«Это ты на фото?»*. "
            "Настоящие снимки имеют расширение `.jpg` или `.png`, а `.apk` устанавливает скрытый троян для кражи банковских приложений и СМС."
        )

    if any(w in q for w in ["стим", "steam", "игр", "скин", "турнир", "чит"]):
        return (
            "В игровой индустрии аккаунты чаще всего крадут через фейковые приглашения на турниры, голосования за команды и «бесплатные читы/скины».\n"
            "**Чеклист защиты:** включи **Steam Guard**, не входи через Steam на незнакомых сайтах и проверь, чтобы в настройках аккаунта был пустым раздел **Web API Key**."
        )

    if any(w in q for w in ["вайфай", "wi-fi", "общественн", "кафе", "метро"]):
        return (
            "В открытых сетях Wi-Fi (кафе, метро, ТЦ) трафик может прослушиваться злоумышленниками (атака Man-in-the-Middle). "
            "Используй публичный Wi-Fi только для просмотра новостей, а для входа в банки и почту переключайся на мобильный интернет."
        )

    if any(w in q for w in ["дипфейк", "deepfake", "голос", "кружочек", "нейросет"]):
        return (
            "Современные нейросети умеют подделывать голос и видеосообщения («кружочки») по 10-секундному образцу речи. "
            "Если знакомый в мессенджере срочно просит перевести деньги — перезвони ему по обычной сотовой связи или задай личный вопрос, ответ на который знаете только вы."
        )

    if any(w in q for w in ["парол", "защит", "2fa", "двухфактор", "безопасност"]):
        return (
            "Базовый стандарт кибергигиены:\n"
            "1. **Двухфакторная аутентификация (2FA)** через приложение-аутентификатор везде, где это доступно.\n"
            "2. **Уникальные сложные пароли** от 12 символов для каждого сервиса.\n"
            "3. **Критическое мышление:** любая искусственная спешка и запугивание — главный маркер мошенников."
        )

    return random.choice([
        (
            "Этот вопрос выходит за рамки стандартных шаблонов кибербезопасности, но я с радостью помогу, если ты свяжешь его с цифровой защитой! "
            "Например, можешь спросить меня про **уловки с банковскими картами (дропперство)**, **защиту игровых аккаунтов**, **подделку голоса в кружочках** или просто вставить сюда странный текст."
        ),
        (
            "Хм, интересная тема! Я специализируюсь на защите информации, разборе мошеннических схем и анализе контента. "
            "Хочешь, расскажу, как устроены современные фишинговые сайты, почему нейросети ошибаются на абстракциях или как настроить 2FA?"
        ),
        (
            "Я пока не умею поддерживать беседу на абсолютно любые отвлечённые темы как огромные языковые модели, зато отлично разбираюсь в цифровой безопасности. "
            "Опиши любую подозрительную ситуацию из сети или вставь сомнительную ссылку — проверим её вместе!"
        )
    ])

page = st.radio(
    "Навигация по модулям:",
    ["Экспертиза изображений (ИИ + Логика + ELA)", "Умный Антифишинг 3.1", "КиберКонсультант AI"],
    horizontal=True,
    label_visibility="collapsed"
)

st.divider()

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

        st.markdown("### Логический аудит визуальных аномалий (Human-in-the-Loop)")
        st.caption("Отметьте очевидные для человека нарушения физики или анатомии, если нейросеть сбило с толку высокое разрешение или сюрреализм:")
        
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
            st.markdown(f"""
            <div style="background-color: rgba(153, 27, 27, 0.45); border: 1px solid #f87171; border-radius: 10px; padding: 16px; margin-top: 10px; margin-bottom: 10px;">
                <span style="color: #ffffff; font-size: 1.05rem; font-weight: 700;">ИТОГОВЫЙ ВЕРДИКТ: Изображение сгенерировано ИИ или содержит синтетические аномалии ({final_fake_prob:.1f}%).</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="background-color: rgba(6, 95, 70, 0.45); border: 1px solid #34d399; border-radius: 10px; padding: 16px; margin-top: 10px; margin-bottom: 10px;">
                <span style="color: #ffffff; font-size: 1.05rem; font-weight: 700;">ИТОГОВЫЙ ВЕРДИКТ: Изображение соответствует реальному снимку ({final_real_prob:.1f}%).</span>
            </div>
            """, unsafe_allow_html=True)
        st.progress(int(final_fake_prob))
elif page == "Умный Антифишинг 3.1":
    st.subheader("Семантический анализатор сообщений и ссылок")
    c1, c2 = st.columns(2)
    if c1.button("Тестовый пример: «Сотрудник Госуслуг»"):
        st.session_state["phish_input"] = "Привет! Я сотрудник Госуслуг, мне нужно узнать ваш код который пришёл вам на почту, назовите его пожалуйста. Мне это нужно чтобы обновить систему, иначе ваши данные могут быть потеряны навсегда!"
    if c2.button("Тестовый пример: «Фишинговая ссылка»"):
        st.session_state["phish_input"] = "Срочно! Ваша карта Сбербанка заблокирована. Подтвердите данные по ссылке http://192.168.0.1"

    user_text = st.text_area("Введите текст сообщения или ссылку (чёрный текст на белом фоне):", value=st.session_state.get("phish_input", ""), height=130)
    if st.button("Запустить глубокий анализ угроз"):
        if not user_text.strip():
            st.markdown("""
            <div style="background-color: rgba(146, 64, 14, 0.45); border: 1px solid #fbbf24; border-radius: 10px; padding: 14px; margin-top: 10px;">
                <span style="color: #ffffff; font-weight: 600;">Введите текст или ссылку для проверки.</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            risk_score, reasons = analyze_phishing(user_text)
            st.metric("Индекс киберугрозы", f"{risk_score} / 100", delta="Критическая угроза" if risk_score >= 50 else "Угроз нет", delta_color="inverse")
            st.progress(risk_score)
            if risk_score >= 50:
                st.markdown(f"""
                <div style="background-color: rgba(153, 27, 27, 0.45); border: 1px solid #f87171; border-radius: 10px; padding: 16px; margin-top: 10px; margin-bottom: 10px;">
                    <span style="color: #ffffff; font-size: 1.05rem; font-weight: 700;">ВЫСОКИЙ РИСК ({risk_score}%): Обнаружены признаки мошенничества или фишинга.</span>
                </div>
                """, unsafe_allow_html=True)
            elif risk_score > 0:
                st.markdown(f"""
                <div style="background-color: rgba(146, 64, 14, 0.45); border: 1px solid #fbbf24; border-radius: 10px; padding: 16px; margin-top: 10px; margin-bottom: 10px;">
                    <span style="color: #ffffff; font-size: 1.05rem; font-weight: 700;">ПОДОЗРИТЕЛЬНЫЙ КОНТЕНТ ({risk_score}%): Выявлены потенциальные маркеры манипуляции.</span>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div style="background-color: rgba(6, 95, 70, 0.45); border: 1px solid #34d399; border-radius: 10px; padding: 16px; margin-top: 10px; margin-bottom: 10px;">
                    <span style="color: #ffffff; font-size: 1.05rem; font-weight: 700;">УГРОЗ НЕ ОБНАРУЖЕНО (0%).</span>
                </div>
                """, unsafe_allow_html=True)
            for r in reasons:
                st.markdown(f"- {r}")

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

    if prompt := st.chat_input("Спросите КиберКонсультанта..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        reply = get_cyber_assistant_reply(prompt)
        st.session_state.messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)
