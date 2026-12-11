package io.github.pepewowpython.osleepy

import org.json.JSONArray
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.io.InputStream
import java.net.HttpURLConnection
import java.net.URL

/**
 * Busca versiones nuevas en GitHub Releases.
 * Única conexión de red de la app: GET de solo lectura a una URL fija de este repositorio.
 * No descarga ni instala nada: solo abre en el navegador la página de la release.
 */
object UpdateChecker {
    const val REPO = "PepewowPython/OSleepy"
    const val API_URL = "https://api.github.com/repos/$REPO/releases?per_page=20"
    const val RELEASES_PAGE = "https://github.com/$REPO/releases"
    private const val TIMEOUT_MS = 8_000
    private const val MAX_BYTES = 1_000_000

    data class Release(val tag: String, val url: String?, val draft: Boolean)
    data class Update(val version: String, val url: String)

    /** Solo se abren páginas de releases de este repositorio. */
    fun safeUrl(url: String?): String =
        if (url != null && url.startsWith("$RELEASES_PAGE/") && !url.contains(' ')) url else RELEASES_PAGE

    fun select(releases: List<Release>, current: String): Update? {
        val currentVersion = Version.parse(current) ?: return null
        var best: Pair<Version, Release>? = null
        for (release in releases) {
            if (release.draft) continue
            val version = Version.parse(release.tag) ?: continue
            if (best == null || version > best.first) best = version to release
        }
        val found = best ?: return null
        return if (found.first > currentVersion) {
            Update(found.second.tag.removePrefix("v"), safeUrl(found.second.url))
        } else {
            null
        }
    }

    fun parse(json: String): List<Release> {
        val array = JSONArray(json)
        val result = mutableListOf<Release>()
        for (i in 0 until array.length()) {
            val item = array.optJSONObject(i) ?: continue
            val tag = item.opt("tag_name") as? String ?: continue
            val url = item.opt("html_url") as? String
            result.add(Release(tag, url, item.optBoolean("draft", false)))
        }
        return result
    }

    @Throws(IOException::class)
    fun fetch(): String {
        val connection = URL(API_URL).openConnection() as HttpURLConnection
        try {
            connection.requestMethod = "GET"
            connection.connectTimeout = TIMEOUT_MS
            connection.readTimeout = TIMEOUT_MS
            connection.setRequestProperty("Accept", "application/vnd.github+json")
            connection.setRequestProperty("User-Agent", "OSleepy-update-check")
            if (connection.responseCode != HttpURLConnection.HTTP_OK) {
                throw IOException("HTTP ${connection.responseCode}")
            }
            return connection.inputStream.use { String(readLimited(it), Charsets.UTF_8) }
        } finally {
            connection.disconnect()
        }
    }

    private fun readLimited(input: InputStream): ByteArray {
        val out = ByteArrayOutputStream()
        val buffer = ByteArray(8192)
        var total = 0
        while (true) {
            val n = input.read(buffer)
            if (n < 0) break
            total += n
            if (total > MAX_BYTES) throw IOException("respuesta demasiado grande")
            out.write(buffer, 0, n)
        }
        return out.toByteArray()
    }

    /** Lanza una excepción si no se pudo comprobar. Llamar fuera del hilo principal. */
    fun check(current: String): Update? = select(parse(fetch()), current)
}
