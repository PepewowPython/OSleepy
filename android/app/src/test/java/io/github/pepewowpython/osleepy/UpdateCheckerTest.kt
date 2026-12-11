package io.github.pepewowpython.osleepy

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class UpdateCheckerTest {
    private val page = UpdateChecker.RELEASES_PAGE

    private fun release(tag: String, draft: Boolean = false, url: String? = "$page/tag/$tag") =
        UpdateChecker.Release(tag, url, draft)

    @Test
    fun versionOrder() {
        val order = listOf("0.1.0a1", "0.1.0b1", "0.1.0b2", "0.1.0b10", "0.1.0rc1", "0.1.0", "0.1.1", "0.2.0b1", "1.0.0")
        val parsed = order.map { Version.parse(it)!! }
        assertEquals(parsed.sorted(), parsed)
        assertNull(Version.parse("latest"))
        assertNull(Version.parse("v1.0.0-beta"))
    }

    @Test
    fun currentVersionIsValid() {
        assertTrue(Version.parse(BuildConfig.VERSION_NAME) != null)
    }

    @Test
    fun selectsNewest() {
        val found = UpdateChecker.select(listOf(release("v0.1.0b3"), release("v0.1.0b5"), release("v0.1.0b4")), "0.1.0b4")
        assertEquals(UpdateChecker.Update("0.1.0b5", "$page/tag/v0.1.0b5"), found)
    }

    @Test
    fun upToDateAndDrafts() {
        assertNull(UpdateChecker.select(listOf(release("v0.1.0b4")), "0.1.0b4"))
        assertNull(UpdateChecker.select(listOf(release("v9.0.0", draft = true)), "0.1.0b4"))
        assertNull(UpdateChecker.select(emptyList(), "0.1.0b4"))
    }

    @Test
    fun foreignUrlsAreReplaced() {
        for (url in listOf("https://evil.example/x.apk", "https://github.com/otro/OSleepy/releases/x", null, "$page/tag/v1 x")) {
            assertEquals(page, UpdateChecker.select(listOf(release("v9.0.0", url = url)), "0.1.0b4")!!.url)
        }
    }
}
