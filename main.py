from pathlib import Path
import time

import cv2
import numpy as np

try:
    import serial
except ImportError:
    serial = None


BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "rostros_registrados"
FACE_SIZE = (200, 200)
UMBRAL_RECONOCIMIENTO = 70
PUERTO_ARDUINO = "COM3"
BAUDIOS_ARDUINO = 9600
TIEMPO_ENTRE_APERTURAS = 5


def crear_reconocedor():
    if not hasattr(cv2, "face"):
        raise RuntimeError(
            "Falta cv2.face. Instala opencv-contrib-python con: "
            "pip install opencv-contrib-python"
        )

    return cv2.face.LBPHFaceRecognizer_create()


def cargar_rostros_registrados():
    faces = []
    labels = []
    label_names = {}
    current_label = 0

    if not DATASET_DIR.exists():
        return faces, labels, label_names

    for persona_dir in sorted(DATASET_DIR.iterdir()):
        if not persona_dir.is_dir():
            continue

        label_names[current_label] = persona_dir.name

        for image_path in sorted(persona_dir.glob("*.png")):
            image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
            if image is None:
                continue

            image = cv2.resize(image, FACE_SIZE)
            faces.append(image)
            labels.append(current_label)

        current_label += 1

    return faces, labels, label_names


def entrenar_reconocedor():
    faces, labels, label_names = cargar_rostros_registrados()
    if not faces:
        return None, {}

    recognizer = crear_reconocedor()
    recognizer.train(faces, np.array(labels))
    return recognizer, label_names


def imprimir_si_cambio(ultimo_mensaje, mensaje):
    if mensaje != ultimo_mensaje:
        print(mensaje)
        return mensaje
    return ultimo_mensaje


def conectar_arduino():
    if serial is None:
        print("pyserial no esta instalado. Instala con: pip install pyserial")
        return None

    try:
        arduino = serial.Serial(PUERTO_ARDUINO, BAUDIOS_ARDUINO)
        time.sleep(2)
        print(f"Arduino conectado en {PUERTO_ARDUINO}")
        return arduino
    except serial.SerialException as error:
        print(f"No se pudo conectar al Arduino en {PUERTO_ARDUINO}: {error}")
        return None


def enviar_open(arduino, ultimo_envio_open):
    if arduino is None:
        return ultimo_envio_open

    ahora = time.time()
    if ahora - ultimo_envio_open < TIEMPO_ENTRE_APERTURAS:
        return ultimo_envio_open

    arduino.write(b"OPEN\n")
    print("Comando enviado al Arduino: OPEN")
    return ahora


# Cargar el clasificador de rostros (Haar Cascade)
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

recognizer, label_names = entrenar_reconocedor()
if recognizer is None:
    print("No hay rostros registrados.")
    print("Registra uno con: python registrar_rostro.py TuNombre")
else:
    print(f"Rostros registrados cargados: {', '.join(label_names.values())}")

arduino = conectar_arduino()

# Abrir la camara (0 = camara de laptop)
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error al abrir la camara")
    exit()

ultimo_mensaje = None
ultimo_envio_open = 0

while True:
    ret, frame = cap.read()
    if not ret:
        print("Error al capturar imagen")
        break

    # Convertir a escala de grises
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detectar rostros
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.3,
        minNeighbors=5,
        minSize=(80, 80),
    )

    if len(faces) == 0:
        ultimo_mensaje = imprimir_si_cambio(ultimo_mensaje, "No se detecta rostro")

    # Dibujar rectangulos y reconocer rostros registrados
    for (x, y, w, h) in faces:
        face_roi = gray[y : y + h, x : x + w]
        face_roi = cv2.resize(face_roi, FACE_SIZE)

        texto = "No registrado"
        color = (0, 0, 255)

        if recognizer is not None:
            label, confianza = recognizer.predict(face_roi)

            if confianza < UMBRAL_RECONOCIMIENTO:
                nombre = label_names.get(label, "Desconocido")
                texto = f"{nombre} ({confianza:.1f})"
                color = (0, 255, 0)
                mensaje = f"Rostro reconocido: {nombre} | confianza: {confianza:.1f}"
                ultimo_envio_open = enviar_open(arduino, ultimo_envio_open)

            else:
                mensaje = f"Rostro no registrado | confianza: {confianza:.1f}"
        else:
            mensaje = "Rostro detectado, pero no hay registros para comparar"

        ultimo_mensaje = imprimir_si_cambio(ultimo_mensaje, mensaje)
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        cv2.putText(
            frame,
            texto,
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            color,
            2,
        )

    # Mostrar la ventana
    cv2.imshow("Deteccion y reconocimiento de rostros", frame)

    # Salir con la tecla ESC
    if cv2.waitKey(1) & 0xFF == 27:
        break

# Liberar recursos
cap.release()
if arduino is not None:
    arduino.close()
cv2.destroyAllWindows()
