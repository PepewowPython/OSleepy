# Guía de uso

## 1. Abrir OSleepy

- **Linux:** busca **OSleepy** en el menú de aplicaciones o ejecuta `osleepy` en una terminal.
- **Windows:** abre `OSleepy.exe`.

Al abrirse, el gatito está despierto: no hay nada programado.

## 2. Idioma

OSleepy usa el idioma de tu sistema: **español** si está en español y **inglés** en cualquier
otro caso. Puedes cambiarlo en cualquier momento con **ES · EN**, arriba a la derecha. Se
traducen todos los textos y mensajes al momento.

Para abrirla siempre en un idioma concreto:

```bash
osleepy --lang es
osleepy --lang en
```

> En esta beta el idioma elegido con el selector no se guarda al cerrar.

## 3. Elegir la acción: Apagar o Suspender

| Acción | Qué hace | Cuándo usarla |
|---|---|---|
| **Apagar** | Cierra todas las aplicaciones y apaga el equipo | Al terminar el día, si no vas a volver pronto |
| **Suspender** | Deja el equipo en reposo con el mínimo consumo. La sesión queda en memoria | Pausas: al despertarlo vuelves a donde estabas en segundos |

Con **Suspender**, despierta el equipo pulsando una tecla, moviendo el ratón o con el botón de
encendido (depende del equipo). OSleepy seguirá abierto y mostrará a qué hora se suspendió.

> En un portátil suspendido la batería se sigue consumiendo, aunque muy poco. Si va a estar
> así muchas horas, mejor apágalo.

## 4. Programar

### Modo «Dentro de»

Apaga el equipo después de un tiempo. Formatos aceptados:

| Escribes | Significa |
|---|---|
| `90` | 90 minutos (un número solo se interpreta como minutos) |
| `45m` | 45 minutos |
| `1h` | 1 hora |
| `1h30m` o `1h 30m` | 1 hora y 30 minutos |
| `2H` | 2 horas (no distingue mayúsculas) |

No se aceptan segundos (`10s`), decimales (`1.5h`) ni números negativos.

### Modo «A las»

Apaga el equipo a una hora concreta, en formato de 24 horas `HH:MM`:

| Escribes | Resultado (si ahora son las 20:00) |
|---|---|
| `23:30` | Hoy a las 23:30 |
| `08:00` | **Mañana** a las 08:00, porque hoy ya pasó |
| `7:05` | Mañana a las 07:05 |

Si la hora ya pasó hoy, OSleepy usa la misma hora de mañana y lo indica con «(mañana)».

### Atajos rápidos

Los botones **15m**, **30m**, **1h** y **2h** rellenan la duración por ti y cambian al modo
«Dentro de». Después pulsa el botón de programar.

### Límites

- **Mínimo 10 segundos** de antelación, para evitar apagados inmediatos por error.
- **Máximo 24 horas**.
- Solo hay **una** acción programada. Para cambiarla, cancélala y prográmala de nuevo.

Si el valor no es válido, el mensaje aparece en rojo debajo del botón. No se abre ninguna ventana.

## 5. Durante la cuenta atrás

- El gatito se duerme («z z»).
- Se muestran el tiempo restante (`HH:MM:SS`), una barra que se va vaciando y la hora prevista.
- **+5 min** pospone la acción cinco minutos. Puedes pulsarlo varias veces, hasta el límite de 24 horas.
- En el **último minuto**:
  - la ventana pasa al frente (aunque estuviera minimizada),
  - suena un aviso,
  - el contador y la barra se ponen en rojo con «Se apagará en breve» o «Se suspenderá en breve».
- Al llegar a cero, OSleepy apaga o suspende el equipo. Al apagar, las aplicaciones se cierran como
  en un apagado normal, así que **guarda tu trabajo antes**.

## 6. Cancelar

- Pulsa **Cancelar** o la tecla **Esc**.
- Si intentas **cerrar la ventana** con algo programado, OSleepy te pide confirmación.
  Si cierras, la acción **se cancela**.

## 7. Atajos de teclado

| Tecla | Acción |
|---|---|
| **Intro** | Programar (en la vista de programación) |
| **Esc** | Cancelar lo programado |

## 8. Modo simulación

Para probar sin apagar ni suspender el equipo:

```bash
osleepy --dry-run
```

El título y el pie de la ventana indican «simulación». Al llegar a cero se muestra el mensaje
«Simulación: aquí se habría apagado el equipo.» (o «suspendido») y no se ejecuta ningún comando.

## 9. Buscar actualizaciones

- Al abrir, OSleepy comprueba en segundo plano si hay una versión más nueva publicada en GitHub.
- Si la hay, arriba a la izquierda aparece **«Nueva versión X · descargar»**. Al pulsarlo se abre
  la página de la release en el navegador, donde eliges qué descargar.
- En el pie, **«buscar actualizaciones»** hace la comprobación a mano y te dice si tienes la
  última versión o si no se pudo comprobar (por ejemplo, sin internet).
- OSleepy **nunca descarga ni instala nada por su cuenta**.
- Para no buscar al abrir: `osleepy --no-update-check`.

## 10. En el móvil (Android)

La app de Android es un temporizador de sueño: al terminar pausa la música y apaga la pantalla.
Ver [ANDROID.md](ANDROID.md).

## 11. Preguntas frecuentes

**¿Funciona si cierro OSleepy?**
No. En esta beta la cuenta atrás vive en la ventana. Puedes minimizarla, pero no cerrarla.

**¿Y si el equipo se suspende?**
Al reanudarse, OSleepy compara con el reloj: si la hora ya pasó, apaga en ese momento.

**¿Necesito ser administrador?**
No. En Ubuntu/Debian, la sesión de escritorio activa puede apagar el equipo sin contraseña.
No ejecutes OSleepy con `sudo`.

**¿Puede reiniciar o hibernar?**
No. OSleepy solo apaga o suspende, a propósito.

**¿Qué diferencia hay entre suspender e hibernar?**
Suspender guarda la sesión en la memoria RAM y vuelve en segundos. Hibernar la guarda en el disco
y apaga del todo. OSleepy solo suspende. En Windows, si la hibernación está activada, el sistema
puede hibernar en lugar de suspender (ver [WINDOWS.md](WINDOWS.md)).

**¿Se queda el idioma que elijo?**
En esta beta no. Usa `--lang` o cambia el idioma de tu sistema.

**¿Qué pasa si cambio la hora del sistema?**
La cuenta atrás se recalcula con el reloj nuevo, así que el momento del apagado puede cambiar.

¿Algo no funciona? Consulta [SOLUCION_DE_PROBLEMAS.md](SOLUCION_DE_PROBLEMAS.md).
