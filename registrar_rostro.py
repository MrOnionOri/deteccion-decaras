import argparse
from pathlib import Path

import cv2


BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "rostros_registrados"
FACE_SIZE = (200, 200)


def nombre_seguro(nombre):
    return "".join(c for c in nombre.strip() if c.isalnum() or c in (" ", "_", "-")).strip()


def detectar_rostro_principal(face_cascade, gray):
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.3,
        minNeighbors=5,
        minSize=(80, 80),
    )

    if len(faces) == 0:
        return None

    return max(faces, key=lambda face: face[2] * face[3])


def main():
    parser = argparse.ArgumentParser(description="Registrar rostros para reconocimiento.")
    parser.add_argument("nombre", help="Nombre de la persona a registrar")
    parser.add_argument("--cantidad", type=int, default=30, help="Cantidad de fotos a guardar")
    args = parser.parse_args()

    nombre = nombre_seguro(args.nombre)
    if not nombre:
        print("Nombre invalido. Usa letras, numeros, espacios, guiones o guion bajo.")
        return

    persona_dir = DATASET_DIR / nombre
    persona_dir.mkdir(parents=True, exist_ok=True)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error al abrir la camara")
        return

    guardadas = len(list(persona_dir.glob("*.png")))
    objetivo = guardadas + args.cantidad
    frame_count = 0

    print(f"Registrando rostro de: {nombre}")
    print("Mira a la camara. Presiona ESC para cancelar.")

    while guardadas < objetivo:
        ret, frame = cap.read()
        if not ret:
            print("Error al capturar imagen")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        rostro = detectar_rostro_principal(face_cascade, gray)

        if rostro is not None:
            x, y, w, h = rostro
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            if frame_count % 5 == 0:
                face_roi = gray[y : y + h, x : x + w]
                face_roi = cv2.resize(face_roi, FACE_SIZE)
                guardadas += 1
                archivo = persona_dir / f"{nombre}_{guardadas:03d}.png"
                cv2.imwrite(str(archivo), face_roi)
                print(f"Rostro guardado {guardadas}/{objetivo}: {archivo.name}")

        cv2.putText(
            frame,
            f"Guardadas: {guardadas}/{objetivo}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
        )
        cv2.imshow("Registrar rostro", frame)

        frame_count += 1
        if cv2.waitKey(1) & 0xFF == 27:
            print("Registro cancelado por el usuario")
            break

    cap.release()
    cv2.destroyAllWindows()

    if guardadas >= objetivo:
        print(f"Registro terminado para {nombre}.")


if __name__ == "__main__":
    main()
