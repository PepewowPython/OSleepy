# Guía de uso

## 1. Abrir OSleepy

- **Linux:** busca **OSleepy** en el menú de aplicaciones o ejecuta `osleepy` en una terminal.
- **Windows:** abre `OSleepy.exe`.

Al abrirse, el gatito está despierto: no hay ningún apagado programado.

## 2. Programar un apagado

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

### Límites

- **Mínimo 10 segundos** de antelación, para evitar apagados inmediatos por error.
- **Máximo 24 horas**.
- Solo hay **un** apagado programado. Para cambiarlo, cancélalo y prográmalo de nuevo.

Si el valor no es válido, el mensaje aparece en rojo debajo del botón. No se abre ninguna ventana.

## 3. Durante la cuenta atrás

- El gatito se duerme («z z»).
- Se muestran el tiempo restante (`HH:MM:SS`), una barra que se va vaciando y la hora prevista.
- En el **último minuto**, el contador y la barra se ponen en rojo con el aviso «Se apagará en breve».
- Al llegar a cero, OSleepy apaga el equipo. Las aplicaciones abiertas se cierran como en un apagado
  normal, así que **guarda tu trabajo antes**.

## 4. Cancelar

- Pulsa **Cancelar** o la tecla **Esc**.
- Si intentas **cerrar la ventana** con un apagado programado, OSleepy te pide confirmación.
  Si cierras, el apagado **se cancela**.

## 5. Atajos de teclado

| Tecla | Acción |
|---|---|
| **Intro** | Programar apagado (en la vista de programación) |
| **Esc** | Cancelar el apagado programado |

## 6. Modo simulación

Para probar sin apagar el equipo:

```bash
osleepy --dry-run
```

El título y el pie de la ventana indican «simulación». Al llegar a cero se muestra el mensaje
«Simulación: aquí se habría apagado el equipo.» y no se ejecuta ningún comando.

## 7. Preguntas frecuentes

**¿Funciona si cierro OSleepy?**
No. En esta beta la cuenta atrás vive en la ventana. Puedes minimizarla, pero no cerrarla.

**¿Y si el equipo se suspende?**
Al reanudarse, OSleepy compara con el reloj: si la hora ya pasó, apaga en ese momento.

**¿Necesito ser administrador?**
No. En Ubuntu/Debian, la sesión de escritorio activa puede apagar el equipo sin contraseña.
No ejecutes OSleepy con `sudo`.

**¿Puede reiniciar o suspender?**
No. OSleepy solo apaga, a propósito.

**¿Qué pasa si cambio la hora del sistema?**
La cuenta atrás se recalcula con el reloj nuevo, así que el momento del apagado puede cambiar.

¿Algo no funciona? Consulta [SOLUCION_DE_PROBLEMAS.md](SOLUCION_DE_PROBLEMAS.md).
