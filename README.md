# Deteccion y reconocimiento de rostros con Arduino

Proyecto en Python que detecta rostros con OpenCV, registra rostros conocidos y reconoce si una persona ya esta guardada. Cuando reconoce un rostro registrado, envia el comando `OPEN` por puerto serial a un Arduino.

## Caracteristicas

- Detecta rostros usando Haar Cascade de OpenCV.
- Permite registrar rostros desde la camara.
- Guarda las imagenes registradas en carpetas por persona.
- Reconoce rostros registrados usando LBPH Face Recognizer.
- Muestra mensajes en terminal cuando un rostro es reconocido o no registrado.
- Envia `OPEN\n` al Arduino cuando reconoce un rostro valido.
- Evita enviar el comando muchas veces seguidas usando una pausa entre aperturas.

## Estructura del proyecto

```text
deteccion decaras/
+-- main.py
+-- registrar_rostro.py
+-- README.md
+-- rostros_registrados/
    +-- NombrePersona/
        +-- NombrePersona_001.png
        +-- NombrePersona_002.png
        +-- ...
```

## Requisitos

- Python 3.10 o superior recomendado.
- Camara web o camara de laptop.
- Arduino conectado por USB, si quieres activar la apertura.
- Dependencias de Python:
  - `opencv-contrib-python`
  - `numpy`
  - `pyserial`

Instala las dependencias con:

```powershell
pip install opencv-contrib-python numpy pyserial
```

> Importante: se usa `opencv-contrib-python` porque el reconocimiento facial LBPH necesita el modulo `cv2.face`.

## Configuracion de Arduino

En `main.py` estan estas constantes:

```python
PUERTO_ARDUINO = "COM3"
BAUDIOS_ARDUINO = 9600
TIEMPO_ENTRE_APERTURAS = 5
```

Si tu Arduino aparece en otro puerto, cambia `COM3` por el puerto correcto, por ejemplo `COM4` o `COM5`.

Cuando el programa reconoce un rostro registrado, envia:

```text
OPEN
```

El Arduino debe leer por serial y reaccionar a ese comando.

Ejemplo basico para Arduino:

```cpp
void setup() {
  Serial.begin(9600);
  pinMode(13, OUTPUT);
}

void loop() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    if (command == "OPEN") {
      digitalWrite(13, HIGH);
      delay(1000);
      digitalWrite(13, LOW);
    }
  }
}
```

## Como registrar un rostro

Abre PowerShell en la carpeta del proyecto:

```powershell
cd "D:\dev\Python\deteccion decaras"
```

Ejecuta:

```powershell
python registrar_rostro.py Fernando
```

El script abrira la camara y guardara varias imagenes del rostro en:

```text
rostros_registrados/Fernando/
```

Por defecto guarda `30` imagenes. Puedes cambiar la cantidad:

```powershell
python registrar_rostro.py Fernando --cantidad 50
```

Recomendaciones al registrar:

- Mira de frente a la camara.
- Mueve un poco la cabeza para capturar variaciones.
- Usa buena iluminacion.
- Evita registrar varias personas al mismo tiempo en la camara.

## Como ejecutar el reconocimiento

Despues de registrar al menos un rostro, ejecuta:

```powershell
python main.py
```

El programa:

1. Carga los rostros guardados.
2. Entrena el reconocedor LBPH.
3. Abre la camara.
4. Intenta conectar con Arduino en `COM3`.
5. Reconoce rostros en vivo.
6. Envia `OPEN` al Arduino cuando encuentra un rostro registrado.

Para salir, presiona `ESC`.

## Mensajes en terminal

Puedes ver mensajes como:

```text
Rostros registrados cargados: Fernando
Arduino conectado en COM3
Rostro reconocido: Fernando | confianza: 42.8
Comando enviado al Arduino: OPEN
Rostro no registrado | confianza: 95.3
No se detecta rostro
```

## Ajustar sensibilidad del reconocimiento

En `main.py`:

```python
UMBRAL_RECONOCIMIENTO = 70
```

En LBPH, un numero de confianza mas bajo significa mejor coincidencia.

- Si reconoce personas incorrectas, baja el umbral, por ejemplo `60`.
- Si no reconoce bien a personas registradas, sube el umbral, por ejemplo `80`.

## Evitar muchos comandos al Arduino

En `main.py`:

```python
TIEMPO_ENTRE_APERTURAS = 5
```

Este valor indica cuantos segundos deben pasar antes de volver a enviar `OPEN`.

## Problemas comunes

### No module named cv2

Instala OpenCV:

```powershell
pip install opencv-contrib-python
```

### Falta cv2.face

Instalaste una version de OpenCV sin modulos contrib. Ejecuta:

```powershell
pip uninstall opencv-python
pip install opencv-contrib-python
```

### No module named serial

Instala pyserial:

```powershell
pip install pyserial
```

### No se pudo conectar al Arduino en COM3

Revisa:

- Que el Arduino este conectado por USB.
- Que el puerto sea correcto.
- Que el monitor serial del IDE de Arduino este cerrado.
- Que `PUERTO_ARDUINO` en `main.py` coincida con el puerto real.

### Error al abrir la camara

Revisa:

- Que otra aplicacion no este usando la camara.
- Que la camara este habilitada en Windows.
- Cambia `cv2.VideoCapture(0)` por `cv2.VideoCapture(1)` si tienes mas de una camara.

## Flujo recomendado

1. Instala dependencias.
2. Conecta la camara.
3. Registra un rostro:

```powershell
python registrar_rostro.py TuNombre
```

4. Conecta Arduino.
5. Ejecuta:

```powershell
python main.py
```

6. Acerca el rostro registrado a la camara y verifica que Arduino reciba `OPEN`.
