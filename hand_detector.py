"""
Módulo de Detección de Gestos con MediaPipe
Proyecto: Piedra, Papel o Tijera
"""

import cv2
import mediapipe as mp
import numpy as np

# Inicializamos las soluciones de MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles


class HandDetector:
    def __init__(self, static_mode=True, max_hands=1, min_detection_confidence=0.5):
        self.hands = mp_hands.Hands(
            static_image_mode=static_mode,
            max_num_hands=max_hands,
            min_detection_confidence=min_detection_confidence
        )

    def find_gesture(self, image_bgr):
        """
        Analiza una imagen en formato BGR (OpenCV).
        Retorna:
            - gesture: 'Piedra', 'Papel', 'Tijera' o 'No reconocido' (o None si no hay mano)
            - annotated_image: Imagen con el esqueleto y puntos dibujados
            - debug_info: Diccionario con el estado de cada dedo para fundamentación
        """
        # Convertir a RGB para MediaPipe
        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        results = self.hands.process(image_rgb)

        annotated_image = image_bgr.copy()

        if not results.multi_hand_landmarks:
            return None, annotated_image, {"status": "No se detectó ninguna mano"}

        # Tomamos la primera mano detectada
        hand_landmarks = results.multi_hand_landmarks[0]

        # Dibujar los 21 puntos anatómicos y sus conexiones
        mp_drawing.draw_landmarks(
            annotated_image,
            hand_landmarks,
            mp_hands.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style()
        )

        lm = hand_landmarks.landmark

        # Reglas geométricas para los 4 dedos principales (Y es menor hacia arriba):
        # Dedo abierto si la punta (TIP) está por encima de la articulación intermedia (PIP)
        index_open = lm[8].y < lm[6].y
        middle_open = lm[12].y < lm[10].y
        ring_open = lm[16].y < lm[14].y
        pinky_open = lm[20].y < lm[18].y

        # Para el pulgar: medimos la distancia de la punta (4) a la base del meñique (17)
        # comparada con la articulación del pulgar (3) a la base del meñique (17)
        dist_thumb_tip = np.hypot(lm[4].x - lm[17].x, lm[4].y - lm[17].y)
        dist_thumb_ip = np.hypot(lm[3].x - lm[17].x, lm[3].y - lm[17].y)
        thumb_open = dist_thumb_tip > dist_thumb_ip

        debug_info = {
            "pulgar": thumb_open,
            "indice": index_open,
            "mayor": middle_open,
            "anular": ring_open,
            "menique": pinky_open,
            "dedos_abiertos_principales": sum([index_open, middle_open, ring_open, pinky_open])
        }

        # Clasificación heurística de Piedra, Papel o Tijera:
        # 1. Piedra: Ninguno de los 4 dedos principales está abierto
        if not index_open and not middle_open and not ring_open and not pinky_open:
            gesture = "Piedra"
        # 2. Papel: Los 4 dedos principales están abiertos (el pulgar puede estar extendido o neutro)
        elif index_open and middle_open and ring_open and pinky_open:
            gesture = "Papel"
        # 3. Tijera: Únicamente índice y mayor abiertos; anular y meñique cerrados
        elif index_open and middle_open and not ring_open and not pinky_open:
            gesture = "Tijera"
        else:
            gesture = "No reconocido"

        return gesture, annotated_image, debug_info
