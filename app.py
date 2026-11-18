import random
import cv2
import numpy as np
import streamlit as st
from PIL import Image
from hand_detector import HandDetector

# Configuración visual de la página
st.set_page_config(
    page_title="Piedra, Papel o Tijera - IA",
    page_icon="✊",
    layout="centered"
)

# Inicializar detector en caché para no recargar el modelo en cada interacción
@st.cache_resource
def get_detector():
    return HandDetector(static_mode=True, max_hands=1, min_detection_confidence=0.5)

detector = get_detector()

# Inicialización del estado de la sesión (Session State)
if "score_user" not in st.session_state:
    st.session_state.score_user = 0
if "score_bot" not in st.session_state:
    st.session_state.score_bot = 0
if "history" not in st.session_state:
    st.session_state.history = []
if "match_winner" not in st.session_state:
    st.session_state.match_winner = None
if "last_image_id" not in st.session_state:
    st.session_state.last_image_id = None

# Mapeo de emojis para cada jugada
EMOJIS = {
    "Piedra": "✊ Piedra",
    "Papel": "✋ Papel",
    "Tijera": "✌️ Tijera"
}

def determine_round_winner(user_move, bot_move):
    if user_move == bot_move:
        return "Empate"
    win_conditions = [
        ("Piedra", "Tijera"),
        ("Papel", "Piedra"),
        ("Tijera", "Papel")
    ]
    if (user_move, bot_move) in win_conditions:
        return "Usuario"
    return "Computadora"

def reset_game():
    st.session_state.score_user = 0
    st.session_state.score_bot = 0
    st.session_state.history = []
    st.session_state.match_winner = None
    st.session_state.last_image_id = None

# Encabezado
st.title("🎮 Piedra, Papel o Tijera con Visión Artificial")
st.caption("Desarrollado con Python, MediaPipe y Streamlit • Formato: Al mejor de 3")

# Marcador visual
col_u, col_vs, col_b = st.columns([2, 1, 2])
with col_u:
    st.metric(label="👤 Vos (Usuario)", value=f"{st.session_state.score_user} pts")
with col_vs:
    st.markdown("<h3 style='text-align: center; margin-top: 10px;'>VS</h3>", unsafe_allow_html=True)
with col_b:
    st.metric(label="🤖 Computadora", value=f"{st.session_state.score_bot} pts")

st.progress(
    min(st.session_state.score_user / 2, 1.0),
    text=f"Objetivo: 2 victorias para ganar la partida"
)

# Verificar si la partida ya terminó
if st.session_state.match_winner:
    if st.session_state.match_winner == "Usuario":
        st.success("🎉 ¡Felicitaciones! ¡Ganaste la partida al mejor de 3!")
        st.balloons()
    else:
        st.error("🤖 ¡La computadora ganó la partida al mejor de 3! ¡Revancha?")
    
    if st.button("🔄 Jugar otra partida", type="primary", use_container_width=True):
        reset_game()
        st.rerun()
else:
    st.markdown("### 📸 Tu turno: Muestra tu jugada a la cámara")
    st.info("Hacé tu gesto (Piedra: puño cerrado | Papel: mano abierta | Tijera: índice y mayor) y sacá la foto.")

    camera_photo = st.camera_input("Capturá tu jugada")

    if camera_photo is not None:
        # Generar un identificador de la foto para no procesar dos veces el mismo frame
        photo_bytes = camera_photo.getvalue()
        photo_id = hash(photo_bytes)

        if photo_id != st.session_state.last_image_id:
            st.session_state.last_image_id = photo_id

            # Convertir imagen para OpenCV
            file_bytes = np.asarray(bytearray(photo_bytes), dtype=np.uint8)
            img_bgr = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

            # Analizar con MediaPipe
            user_gesture, annotated_bgr, debug_info = detector.find_gesture(img_bgr)

            # Convertir imagen anotada para mostrar en Streamlit (RGB)
            annotated_rgb = cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB)

            st.markdown("---")
            if user_gesture is None:
                st.warning("⚠️ No se detectó ninguna mano en la foto. Probá acercarte un poco o mejorar la iluminación.")
                st.image(annotated_rgb, caption="Vista previa analizada", use_container_width=True)
            elif user_gesture == "No reconocido":
                st.warning("🤔 Gesto no reconocido. Asegurate de hacer claramente Piedra, Papel o Tijera con la mano orientada hacia arriba.")
                st.image(annotated_rgb, caption="Puntos anatómicos detectados", use_container_width=True)
                with st.expander("🔍 Ver qué detectó la IA en tus dedos"):
                    st.json(debug_info)
            else:
                # Jugada válida de Piedra, Papel o Tijera
                bot_gesture = random.choice(["Piedra", "Papel", "Tijera"])
                round_result = determine_round_winner(user_gesture, bot_gesture)

                # Actualizar marcador
                if round_result == "Usuario":
                    st.session_state.score_user += 1
                elif round_result == "Computadora":
                    st.session_state.score_bot += 1

                st.session_state.history.append({
                    "Ronda": len(st.session_state.history) + 1,
                    "Usuario": EMOJIS[user_gesture],
                    "Máquina": EMOJIS[bot_gesture],
                    "Resultado": "Ganaste" if round_result == "Usuario" else ("Perdiste" if round_result == "Computadora" else "Empate")
                })

                # Verificar si alguien ganó la partida (primero a 2 victorias)
                if st.session_state.score_user >= 2:
                    st.session_state.match_winner = "Usuario"
                elif st.session_state.score_bot >= 2:
                    st.session_state.match_winner = "Computadora"

                # Mostrar resultado de la ronda
                res_col1, res_col2 = st.columns(2)
                with res_col1:
                    st.markdown(f"#### Tu jugada:\n## {EMOJIS[user_gesture]}")
                    st.image(annotated_rgb, caption="Esqueleto detectado por MediaPipe", use_container_width=True)
                with res_col2:
                    st.markdown(f"#### Jugada de la máquina:\n## {EMOJIS[bot_gesture]}")
                    if round_result == "Usuario":
                        st.success("✅ ¡Punto para vos!")
                    elif round_result == "Computadora":
                        st.error("❌ ¡Punto para la máquina!")
                    else:
                        st.info("🤝 ¡Empate en esta ronda!")

                with st.expander("🔬 Fundamentación técnica (¿Cómo tomó la decisión la IA?)"):
                    st.markdown(
                        f"""
                        - **Modelo:** MediaPipe Hand Landmark Detector (Regresión de 21 coordenadas 3D).
                        - **Dedos detectados como abiertos:** {debug_info.get('dedos_abiertos_principales', 0)} de 4 principales.
                        - **Detalle por dedo:**
                          - Índice: `{'Abierto' if debug_info.get('indice') else 'Cerrado'}`
                          - Mayor: `{'Abierto' if debug_info.get('mayor') else 'Cerrado'}`
                          - Anular: `{'Abierto' if debug_info.get('anular') else 'Cerrado'}`
                          - Meñique: `{'Abierto' if debug_info.get('menique') else 'Cerrado'}`
                          - Pulgar: `{'Extendida' if debug_info.get('pulgar') else 'Plegado'}`
                        - **Veredicto algorítmico:** **{user_gesture}**
                        """
                    )
                
                # Botón para continuar
                if st.session_state.match_winner is None:
                    st.button("👉 Siguiente ronda (Sacar otra foto)", use_container_width=True)

# Sección de Historial y Reinicio
st.markdown("---")
h_col1, h_col2 = st.columns([3, 1])
with h_col1:
    if st.session_state.history:
        with st.expander("📜 Ver historial de rondas jugadas"):
            st.table(st.session_state.history)
with h_col2:
    if st.button("🔄 Reiniciar juego", use_container_width=True):
        reset_game()
        st.rerun()
