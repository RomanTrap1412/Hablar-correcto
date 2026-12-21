import random
import sounddevice as sd
import scipy.io.wavfile as wav
import speech_recognition as sr
from googletrans import Translator

# Configuración de la grabación.
duration = 5
sample_rate = 44100

# Palabras en español según el nivel.
niveles = {
    "1": ["gato", "perro", "manzana", "agua", "libro", "elefante"],
    "2": ["ventana", "montaña", "mariposa", "espejo", "cuchara", "invierno"],
    "3": ["responsabilidad", "independencia", "imaginación",
          "comunicación", "temperatura", "electricidad"]
}

recognizer = sr.Recognizer()
translator = Translator()

print("===================================")
print("       🎙 HABLA CORRECTO 🎙")
print("===================================")
print("Leé la palabra en español y pronunciá su traducción al inglés.")
print("Tenés 5 segundos para hablar, 5 palabras y 3 vidas.")
print("Cada respuesta correcta vale 10 puntos.")

while True:
    print("\nSeleccioná una dificultad:")
    print("1. Fácil")
    print("2. Normal")
    print("3. Difícil")

    nivel = input("Opción: ").strip()
    while nivel not in niveles:
        nivel = input("Opción inválida. Elegí 1, 2 o 3: ").strip()

    palabras = random.sample(niveles[nivel], 5)
    puntos = 0
    vidas = 3
    jugado = 0

    for i, palabra in enumerate(palabras, 1):
        if vidas == 0:
            break

        print(f"\n--- Ronda {i}/5 ---")
        print(f"❤️ Vidas: {vidas} | ⭐ Puntos: {puntos}")
        print(f"Traducí al inglés: {palabra.upper()}")
        input("Presioná Enter cuando estés listo...")

        # Google Translate obtiene la respuesta esperada.
        try:
            traduccion = translator.translate(palabra, src="es", dest="en")
            respuesta_correcta = traduccion.text.lower().strip(" .!?")
        except Exception as e:
            print(f"Error de traducción: {e}")
            print("No se descontaron vidas. Se termina esta partida.")
            break

        try:
            print("🎙 Habla ahora...")
            recording = sd.rec(
                int(duration * sample_rate),
                samplerate=sample_rate,
                channels=1,
                dtype="int16"
            )
            sd.wait()
            wav.write("output.wav", sample_rate, recording)
            print("✅ Grabación completa, reconociendo...")

            with sr.AudioFile("output.wav") as source:
                audio = recognizer.record(source)

            # El jugador ahora pronuncia una palabra en inglés.
            text = recognizer.recognize_google(audio, language="en-US")
            text = text.lower().strip(" .!?")
            jugado += 1
            print("📝 Dijiste:", text)

            if text == respuesta_correcta:
                puntos += 10
                print("✅ ¡Correcto! +10 puntos")
            else:
                vidas -= 1
                print("❌ Incorrecto. Perdiste una vida.")
                print("La respuesta esperada era:", respuesta_correcta)

        except sr.UnknownValueError:
            jugado += 1
            vidas -= 1
            print("❌ No se reconoció tu voz. Perdiste una vida.")
            print("La respuesta esperada era:", respuesta_correcta)

        except (sr.RequestError, sd.PortAudioError, OSError) as e:
            print(f"No se pudo completar la ronda: {e}")
            print("No se descontaron vidas. Se termina esta partida.")
            break

    print("\n========== FIN DEL JUEGO ==========")
    print(f"⭐ Puntuación: {puntos}/50")
    print(f"❤️ Vidas restantes: {vidas}")
    print(f"Palabras respondidas: {jugado}/5")

    if vidas == 0:
        print("GAME OVER. ¡Seguí practicando!")
    elif puntos == 50:
        print("🏆 ¡Perfecto! ¡Acertaste las 5 palabras!")
    elif jugado == 5:
        print("¡Muy bien! Completaste las cinco rondas.")
    else:
        print("Partida interrumpida por un problema técnico.")

    if input("\n¿Querés jugar otra vez? (s/n): ").strip().lower() != "s":
        print("¡Gracias por jugar!")
        break
