package io.github.pepewowpython.osleepy

/** Versión tipo PEP 440 simplificada: 0.1.0b4 < 0.1.0rc1 < 0.1.0 < 0.1.1. */
data class Version(
    val major: Int,
    val minor: Int,
    val patch: Int,
    val stage: Int,
    val number: Int,
) : Comparable<Version> {

    override fun compareTo(other: Version): Int =
        compareValuesBy(this, other, { it.major }, { it.minor }, { it.patch }, { it.stage }, { it.number })

    companion object {
        private val RE = Regex("""^v?(\d+)\.(\d+)(?:\.(\d+))?(?:(a|b|rc)(\d+))?$""")

        fun parse(text: String?): Version? {
            val match = RE.matchEntire(text?.trim() ?: return null) ?: return null
            val g = match.groupValues
            val stage = when (g[4]) {
                "a" -> 0
                "b" -> 1
                "rc" -> 2
                else -> 3
            }
            return Version(g[1].toInt(), g[2].toInt(), g[3].toIntOrNull() ?: 0, stage, g[5].toIntOrNull() ?: 0)
        }
    }
}
