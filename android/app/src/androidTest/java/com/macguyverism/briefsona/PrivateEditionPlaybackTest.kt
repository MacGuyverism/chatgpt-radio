package com.macguyverism.briefsona

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.datastore.preferences.core.edit
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import java.time.LocalDate
import kotlinx.coroutines.runBlocking
import org.json.JSONObject
import org.junit.Rule
import org.junit.Test

class PrivateEditionPlaybackTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()

    @Test fun downloadedEditionPlaysOnItsStation() {
        val context = compose.activity.applicationContext
        val fixture = InstrumentationRegistry.getArguments().getString("stationFixture")
        val file = File(context.filesDir, "station-test.mp3")
        val metadata = if (fixture != null) {
            File(context.filesDir, "station-test.json").readText()
        } else {
            context.assets.open("station-cues/news_music.mp3").use { input ->
                file.outputStream().use { output -> input.copyTo(output) }
            }
            val reader = android.media.MediaMetadataRetriever()
            val duration = try {
                reader.setDataSource(file.absolutePath)
                reader.extractMetadata(android.media.MediaMetadataRetriever.METADATA_KEY_DURATION)!!.toLong()
            } finally { reader.release() }
            """{"schema_version":1,"duration_ms":$duration,"chapters":[{"title":"Ports","reporter":"Lee","start_ms":0,"end_ms":$duration}]}"""
        }
        val station = StationProfile(name = "Harbor")
        val entry = Episode("private/${station.id}/${java.util.UUID.randomUUID()}.mp3", LocalDate.now().toString(),
            "", metadata, JSONObject(metadata).getLong("duration_ms"), file.absolutePath)
        runBlocking {
            StationDatabase.get(context).save(station)
            Library.get(context).episodes().insert(entry)
            context.settings.edit { it[Prefs.loadedStation] = station.id }
        }
        compose.waitUntil(60_000) { compose.onAllNodesWithText("Harbor").fetchSemanticsNodes().isNotEmpty() }
        compose.waitUntil(60_000) {
            compose.onAllNodes(hasContentDescription("Play") and isEnabled()).fetchSemanticsNodes().isNotEmpty()
        }
        compose.onNodeWithContentDescription("Play").performClick()
        compose.waitUntil(60_000) {
            runBlocking { (Library.get(context).episodes().find(entry.id)?.position ?: 0) > 0 }
        }
    }
}
