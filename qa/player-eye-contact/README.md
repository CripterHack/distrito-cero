# Contacto del párpado con el globo ocular

En **Ébano**, la banda superior de la esclerótica recibía más luz que la inferior. Con luz diurna de 0,82, su luminancia media bajó de 116,05 a 75,52 mientras la zona inferior pasó de 98,64 a 93,86. Ahora el párpado proyecta una sombra sobre la franja que cubre. El color del iris seleccionado sigue visible. La lámina frontal sitúa esos cambios junto al residente del Mercado bajo la misma luz. [Retratos](rostros.webp) · [Detalle de tres tonos](ojos.webp)

La prueba utiliza el jugador LOD0 del renderer de calle. Trigo, Ébano y Marfil comparten rostro, iris Café y pose para aislar el efecto del tono de piel. Cada toma se repite de frente y a 35°, con niveles de luz diurna 0,82 y 0,18, lluvia y bloom a cero. En cada una de las seis tomas frontales, la banda superior pasó de ser 9,80–18,34 unidades más clara que la inferior a estar 15,31–24,99 unidades por debajo. La franja inferior conservó el 94,4–95,3 % de su luminancia y el iris, el 78,9–81,7 %.

## Cómo se mide

El primer pase guarda el color final del HTML sin modificar. Una segunda página de diagnóstico conserva la misma geometría animada, profundidad y descartes de fragmentos. Únicamente sustituye la salida de color de la escena para identificar la esclerótica, el iris y la pareja pupila-limbo. La máscara se lee antes del posprocesado y en la misma resolución que el color final, 516 × 492. Cada columna de la abertura aporta su 35 % superior, 30 % central y 35 % inferior. Los promedios usan Y′ = 0,2126 R′ + 0,7152 G′ + 0,0722 B′ en la imagen de 8 bits. Son medidas comparativas de color de pantalla.

La comprobación exige que la banda superior quede al menos ocho unidades por debajo de la inferior en las seis combinaciones frontales y que la inferior conserve al menos el 90 % de su luminancia anterior. El iris debe conservar al menos el 75 % y la cobertura visible de las superficies debe coincidir en ambas orientaciones. Las cuatro imágenes del residente también se comparan píxel a píxel con la revisión anterior.

La secuencia de parpadeo cubre cierre y reapertura durante 170 ms. A los 85 ms, la máscara debe contener cero píxeles de las tres superficies. La prueba de mirada mantiene la cámara y el esqueleto en la pose de 1 s y cambia el reloj visual de la fijación de 2,39 a 2,59 s. El centroide visible de cada iris se desplazó entre 0,11 y 0,16 píxeles. La diferencia entre las bandas superior e inferior se mantuvo en −18,34 y −19,09 unidades durante las dos fijaciones. El control exige un desplazamiento mínimo de 0,1 píxeles y una sombra de al menos ocho unidades en ambas. [Parpadeo](parpadeo.webp) · [Dos fijaciones](mirada.webp) · [Mediciones, cámaras y huellas](mediciones.json)

## Reproducir

Desde la raíz del repositorio, con Chromium, Playwright, NumPy y Pillow, ejecuta las capturas contra el HTML de la v0.20.32 y el HTML que incorporó el cambio del párpado. Las huellas de los dos binarios ensayados están en las mediciones.

```sh
DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/capture_eye_contact.py --html /ruta/v0.20.32.html --output artifacts/eye-contact/before
DC_QA_BROWSER=/usr/bin/chromium python3 tools/qa/capture_eye_contact.py --html /ruta/candidata.html --output artifacts/eye-contact/after
python3 tools/qa/compare_eye_contact.py --before artifacts/eye-contact/before --after artifacts/eye-contact/after --output qa/player-eye-contact
```

El control del residente compara los binarios que aíslan el cambio del ojo del jugador. Una revisión que cambie intencionadamente la iluminación de la calle o el material del residente necesita generar su propia referencia para ese control.
