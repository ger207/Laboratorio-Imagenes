# 🎮 Piedra, Papel o Tijera con Visión Artificial (MediaPipe + Streamlit)

Aplicación interactiva desarrollada en Python para el desafío de prototipado rápido con Inteligencia Artificial.

---

## 🚀 Cómo ejecutar la aplicación

Podés ejecutar la app directamente usando el entorno virtual creado:

```bash
# Opción 1: Con uv
python -m uv run streamlit run app.py

# Opción 2: Usando directamente el entorno virtual de Windows
.venv\Scripts\streamlit run app.py
```

Luego se abrirá automáticamente en tu navegador en: `http://localhost:8501`.

---

## 🎓 Guía para la Defensa en Clase

Esta sección responde directamente a las pautas de evaluación del trabajo:

### 1. ¿Qué tecnología elegiste y por qué frente a otras opciones?
- **Tecnología principal:** **MediaPipe Hands** (Google) junto con **Python** y **Streamlit**.
- **Comparativa con otras opciones:**
  - *Frente a entrenar un clasificador desde cero (ej. Teachable Machine o CNN en Keras):* Entrenar una red con fotos completas requiere cientos de ejemplos y suele memorizar el fondo de la habitación o el tono de piel (sobreajuste). MediaPipe ya fue entrenado con millones de manos diversas y es invariante al fondo.
  - *Frente a JavaScript / ml5.js:* Python nos permitió gestionar el entorno limpiamente con `uv` y utilizar una interfaz web interactiva con `Streamlit` para gestionar el estado de la partida (*al mejor de 3*) sin lidiar con arquitecturas cliente-servidor complejas.

### 2. ¿Cómo funciona internamente?
- **Tarea que realiza el modelo de IA:** **Estimación de puntos clave / Regresión de coordenadas (*Keypoint Regression*)**, no una simple clasificación de imagen.
- **Datos que alimentan la predicción:** Recibe los píxeles de una imagen RGB capturada por la cámara y predice las coordenadas espaciales $(x, y, z)$ de **21 puntos anatómicos** (nudillos, articulaciones intermedias y puntas de los dedos).
- **Lógica de decisión (Algoritmo de clasificación de gestos):**
  - Comparamos la coordenada $Y$ de la punta de cada dedo con su articulación intermedia. Como en la pantalla el eje $Y$ crece hacia abajo, si $Y_{\text{punta}} < Y_{\text{articulación}}$, el dedo está extendido (hacia arriba).
  - **Piedra:** 0 dedos principales extendidos (puño cerrado).
  - **Papel:** 4 o 5 dedos extendidos (mano abierta).
  - **Tijera:** Exactamente 2 dedos extendidos (índice y mayor).

### 3. ¿Qué decisiones tomaste?
- **Formato al mejor de 3:** En lugar de una demo sin fin, le dimos estructura de juego competitivo para mejorar la experiencia de usuario.
- **Captura con foto en vez de WebRTC continuo:** Priorizamos estabilidad y portabilidad dentro del límite de 60 minutos, evitando problemas de latencia o permisos de red complejos.
- **Inspección pedagógica (*Expander* en la interfaz):** Agregamos una sección desplegable en la web que muestra el estado de cada dedo detectado para transparentar la "caja negra" del modelo durante la exposición.

### 4. Límites, sesgos y qué seguir explorando
- **Límites observados:**
  - Si la mano se coloca en posición horizontal en vez de vertical, la regla de $Y_{\text{punta}} < Y_{\text{articulación}}$ puede fallar (requeriría calcular vectores de ángulo respecto a la muñeca).
  - Condiciones de iluminación muy baja dificultan la segmentación previa de la mano.
- **Próximos pasos a explorar:**
  - Agregar detección de ángulo de rotación de la muñeca para permitir gestos en cualquier inclinación.
  - Modo multijugador con detección simultánea de dos manos en el mismo encuadre.
