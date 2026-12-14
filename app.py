import streamlit as st
import tensorflow as tf
import numpy as np
from PIL import Image, ImageChops, ImageEnhance
import io
import re
import os
import gdown

# Настройка страницы
st.set_page_config(page_title="КиберЩит AI — Верификация контента", page_icon="🛡️", layout="wide")

st.title("🛡️ КиберЩит AI: Платформа верификации цифрового контента")
st.markdown("Интеллектуальная система выявления ИИ-генераций, цифрового монтажа и фишинговых угроз.")

# Автоскачивание модели с Google Диска и загрузка в память
@st.cache_resource
def load_ai_model():
    model_path = 'ai_detector_model.h5'
    if not os.path.exists(model_path):
        file_id = '1a2E928uuyZ67U2LW17aXL9n1lc5c9TO_'
        gdown.download(id=file_id, output=model_path, quiet=False)
    return tf.keras.models.load_model(model_path)

try:
    with st.spinner("Загрузка нейросети..."):
        model = load_ai_model()
except Exception as e:
    st.error(f"Ошибка загрузки модели: {e}")

# Функция криминалистического анализа ELA (Error Level Analysis)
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
    ela_image = ImageEnhance.Brightness(ela_image).enhance(scale)
    return ela_image

# Вкладки интерфейса
tab1, tab2 = st.tabs(["🖼️ Анализ изображений (ИИ + Фотошоп)", "🔗 Проверка ссылок и сообщений"])

with tab1:
    st.subheader("Загрузите изображение для комплексной экспертизы")
    uploaded_file = st.file_uploader("Выберите файл (JPG, PNG, WEBP)", type=["jpg", "jpeg", "png", "webp"])
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        
        col1, col2 = st.columns(2)
        with col1:
            st.image(image, caption="Исходное изображение", use_container_width=True)
            
        with col2:
            ela_res = perform_ela(image)
            st.image(ela_res, caption="ELA-карта (подсветка аномалий сжатия / фотошопа)", use_container_width=True)
            
        st.divider()
        st.subheader("🔍 Вердикт нейросети и анализ метаданных")
        
        # Подготовка картинки под размер модели (64x64)
        img_resized = image.convert('RGB').resize((64, 64))
        img_array = tf.keras.utils.img_to_array(img_resized)
        img_array = tf.expand_dims(img_array, 0)
        
        # Предсказание (в CIFAKE: 0 = FAKE, 1 = REAL)
        prediction = model.predict(img_array)[0][0]
        real_prob = float(prediction) * 100
        fake_prob = (1.0 - float(prediction)) * 100
        
        if fake_prob > 50:
            st.error(f"⚠️ **Обнаружены признаки генерации ИИ!** (Вероятность ИИ: **{fake_prob:.1f}%**)")
        else:
            st.success(f"✅ **Изображение выглядит подлинным.** (Вероятность оригинала: **{real_prob:.1f}%**)")
            
        st.progress(int(fake_prob), text=f"Шкала риска ИИ-генерации: {fake_prob:.1f}%")
        
        # Проверка метаданных EXIF
        with st.expander("📄 Посмотреть технические метаданные файла (EXIF)"):
            exif_data = image.getexif()
            if exif_data:
                st.write(f"Найдено тегов метаданных: {len(exif_data)}. Это характерно для реальных камер.")
            else:
                st.warning("Метаданные EXIF отсутствуют. Часто встречается у ИИ-картинок или после пересылки в мессенджерах.")

with tab2:
    st.subheader("Проверка текста и ссылок на фишинг и социальную инженерию")
    user_text = st.text_area("Вставьте подозрительное сообщение или ссылку сюда:", height=120)
    
    if st.button("Проверить на угрозы"):
        if not user_text.strip():
            st.warning("Введите текст или ссылку для проверки.")
        else:
            risk_score = 0
            reasons = []
            
            if "http://" in user_text.lower():
                risk_score += 30
                reasons.append("Используется незащищенный протокол HTTP без шифрования.")
            if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', user_text):
                risk_score += 40
                reasons.append("Ссылка ведет напрямую на IP-адрес вместо нормального домена.")
            
            trigger_words = ["срочно", "выигрыш", "заблокирован", "пароль", "карта", "код из смс", "подтвердите", "бесплатно", "приз"]
            found_words = [w for w in trigger_words if w in user_text.lower()]
            if found_words:
                risk_score += len(found_words) * 15
                reasons.append(f"Обнаружены слова-приманки социальной инженерии: {', '.join(found_words)}.")
                
            risk_score = min(risk_score, 100)
            
            if risk_score >= 50:
                st.error(f"🚨 **Высокий риск мошенничества / фишинга ({risk_score}%)!**")
            elif risk_score > 0:
                st.warning(f"⚠️ **Подозрительный контент (Риск: {risk_score}%). Будьте осторожны.**")
            else:
                st.success("✅ **Явных признаков фишинга не обнаружено.**")
                
            for r in reasons:
                st.write(f"- {r}")
