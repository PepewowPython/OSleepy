# Publicar una versión

Las releases se publican solas con el workflow **Build** al subir una etiqueta `v*`.
La app de escritorio y la de Android consultan esas releases para avisar de versiones nuevas.

## 1. Preparar el número de versión

Cambia la versión en **los tres** sitios (la prueba `tests/test_versions.py` falla si no coinciden):

| Archivo | Campo |
|---|---|
| `osleepy/__init__.py` | `__version__ = "0.1.0b5"` |
| `pyproject.toml` | `version = "0.1.0b5"` |
| `android/app/build.gradle.kts` | `versionName = "0.1.0b5"` y `versionCode` **+1** |

Formato: `MAYOR.MENOR.PARCHE` y, si es una prueba, `a1`, `b1` o `rc1`
(`0.1.0b4 < 0.1.0b5 < 0.1.0rc1 < 0.1.0`).

## 2. Registrar los cambios

Añade en `CHANGELOG.md` una sección `## [0.1.0b5] — AAAA-MM-DD`. Su contenido se usa como
descripción de la release.

## 3. Comprobar y publicar

```bash
python3 -m unittest
git commit -am "Versión 0.1.0b5"
git push
git tag v0.1.0b5
git push origin v0.1.0b5
```

El workflow compila y prueba las tres plataformas y crea la release **v0.1.0b5** (marcada como
*pre-release*) con:

- `osleepy_0.1.0~b5_all.deb`
- `OSleepy.exe`
- `OSleepy-0.1.0b5.apk`

## Clave de firma de Android

Android solo permite instalar una actualización encima de la anterior si **las dos están firmadas
con la misma clave**. Sin clave propia, cada compilación en GitHub usa una clave de depuración
distinta, y el usuario tendría que desinstalar antes de actualizar.

### Crear la clave (una sola vez)

```bash
mkdir -p ~/osleepy-firma && cd ~/osleepy-firma
openssl req -x509 -newkey rsa:4096 -sha256 -days 10000 -nodes \
  -keyout clave.pem -out cert.pem -subj "/CN=OSleepy"
openssl pkcs12 -export -inkey clave.pem -in cert.pem -name osleepy -out osleepy.p12
rm clave.pem
```

`openssl` pedirá una contraseña para el archivo `osleepy.p12`.

> ⚠️ **Guarda `osleepy.p12` y su contraseña en un lugar seguro y con copia.** Si se pierden, las
> versiones futuras no podrán instalarse encima de las existentes. **Nunca** la subas al repositorio
> (`.gitignore` ya excluye `*.p12`).

### Guardarla en GitHub como secretos

```bash
base64 -w0 osleepy.p12 | gh secret set ANDROID_KEYSTORE_B64 -R PepewowPython/OSleepy
gh secret set ANDROID_KEYSTORE_PASSWORD -R PepewowPython/OSleepy   # contraseña del .p12
gh secret set ANDROID_KEY_PASSWORD -R PepewowPython/OSleepy        # la misma contraseña
echo -n osleepy | gh secret set ANDROID_KEY_ALIAS -R PepewowPython/OSleepy
```

A partir de ese momento, el workflow firma el APK con esta clave. Si los secretos no existen,
muestra un aviso y firma con la clave de depuración.
