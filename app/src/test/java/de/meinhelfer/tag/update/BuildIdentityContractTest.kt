package de.meinhelfer.tag.update

import de.meinhelfer.tag.BuildConfig
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.lang.reflect.Modifier

class BuildIdentityContractTest {
    private data class Identity(val applicationId: String, val channel: String, val versionName: String)

    private val expected = when (BuildConfig.BUILD_TYPE) {
        "debug" -> Identity("de.meinhelfer.tag", "dev", "0.97.0-dev.1")
        "release" -> Identity("de.meinhelfer.tag.stable", "stable", "0.97.0-dev.1")
        "lab" -> Identity("de.meinhelfer.tag.lab", "disabled", "0.97.0-dev.1-lab")
        else -> error("Unexpected application build type: ${BuildConfig.BUILD_TYPE}")
    }

    @Test
    fun applicationIdMatchesBuildType() {
        assertEquals(expected.applicationId, BuildConfig.APPLICATION_ID)
    }

    @Test
    fun updateChannelIsFixedForBuildType() {
        val channel = BuildConfig::class.java.getField("UPDATE_CHANNEL")
        assertTrue(Modifier.isStatic(channel.modifiers))
        assertTrue(Modifier.isFinal(channel.modifiers))
        assertEquals(expected.channel, channel.get(null))
    }

    @Test
    fun namespaceRemainsShared() {
        assertEquals("de.meinhelfer.tag", BuildConfig::class.java.packageName)
    }

    @Test
    fun versionMatchesExistingBuildType() {
        assertEquals(102, BuildConfig.VERSION_CODE)
        assertEquals(expected.versionName, BuildConfig.VERSION_NAME)
    }
}
