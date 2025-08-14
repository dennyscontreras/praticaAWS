import streamlit as st
import requests
import base64


URL_AUDIO_A_TEXTO = "https://iw4kvr9ce4.execute-api.us-east-1.amazonaws.com/default/AudioTexto"
URL_TEXTO_A_AUDIO = "https://rz29ssvmwg.execute-api.us-east-1.amazonaws.com/default/textoaudio"

# Configuración de página
st.set_page_config(page_title="🎙 Transcribe & Polly", layout="wide")

# Estado inicial
if "texto_actual" not in st.session_state:
    st.session_state.texto_actual = ""
if "audio_creado" not in st.session_state:
    st.session_state.audio_creado = None

# Estilo CSS
st.markdown("""
    <style>
    .title-container {
        text-align: center;
        color: white;
        background: linear-gradient(90deg, #ef1023, #ff6a00);
        padding: 15px;
        border-radius: 12px;
        margin-bottom: 25px;
        font-size: 26px;
        font-weight: bold;
    }
    .stButton>button {
        background-color: #ef1023;
        color: white;
        border-radius: 8px;
        padding: 0.6em 1em;
        border: none;
    }
    .stButton>button:hover {
        background-color: #d90e1f;
    }
    .box {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
    }
    </style>
""", unsafe_allow_html=True)

# Encabezado
st.markdown("<div class='title-container'>🎤 Transcripción y Síntesis de Voz con AWS</div>", unsafe_allow_html=True)

# Layout de dos columnas
col1, col2 = st.columns(2)

# --- Columna 1: Audio a Texto ---
with col1:
    with st.container():
        st.markdown("<div class='box'>", unsafe_allow_html=True)
        st.subheader("🎧 Audio a Texto")
        archivo_audio = st.file_uploader(
            "Selecciona un archivo de audio",
            type=["wav", "mp3", "ogg","m4a","aac"],
            key="audio1"
        )

        if archivo_audio:
            st.audio(archivo_audio, format="audio/wav")
            if st.button("🔍 Convertir a Texto", key="btn1", help="Click para transcribir"):
                try:
                    with st.spinner("Procesando audio..."):
                        audio_data = archivo_audio.read()
                        audio_base64 = base64.b64encode(audio_data).decode("utf-8")

                        response = requests.post(
                            URL_AUDIO_A_TEXTO,
                            json={"body": audio_base64},
                            headers={"Content-Type": "application/json"}
                        )

                        if response.ok:
                            resultado = response.json()
                            st.session_state.texto_actual = resultado.get("texto", "")
                            st.success("✅ Transcripción completada")
                            #print(resultado)
                        else:
                            st.error(f"❌ Error en la API: {response.status_code}")

                except Exception as err:
                    st.error(f"⚠ No se pudo conectar a la API: {err}")
        st.markdown("</div>", unsafe_allow_html=True)

# --- Columna 2: Texto a Audio ---
with col2:
    with st.container():
        st.markdown("<div class='box'>", unsafe_allow_html=True)
        st.subheader("📝 Texto a Audio")
        if st.session_state.texto_actual:
            st.session_state.texto_actual = st.text_area(
                "Edita el texto:",
                value=st.session_state.texto_actual,
                height=200
            )

            if st.button("🎙 Generar Audio", key="btn2"):
                try:
                    with st.spinner("Creando audio..."):
                        response = requests.post(
                            URL_TEXTO_A_AUDIO,
                            data=st.session_state.texto_actual,
                            headers={"Content-Type": "text/plain"}
                        )

                        if response.ok:
                            resultado_audio = response.json()
                            audio_b64 = resultado_audio.get("audio_base64", "")
                            if audio_b64:
                                st.session_state.audio_creado = base64.b64decode(audio_b64)
                                st.success("✅ Audio generado correctamente")
                            else:
                                st.warning("⚠ La API no devolvió audio")
                        else:
                            st.error(f"❌ Error en la API: {response.status_code}")

                except Exception as err:
                    st.error(f"⚠ No se pudo conectar a la API: {err}")

        if st.session_state.audio_creado:
            st.subheader("▶ Reproducir Audio Generado")
            st.audio(st.session_state.audio_creado, format="audio/mp3")
        st.markdown("</div>", unsafe_allow_html=True)
