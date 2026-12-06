package com.macguyverism.briefsona

import android.content.res.AssetManager
import org.json.JSONObject

internal class BroadcastTemplates(assets: AssetManager) {
    private val catalog = assets.open("phase4-templates.json").bufferedReader().use { JSONObject(it.readText()) }
    private val prompts = catalog.getJSONObject("segments")
    private val stations = catalog.getJSONObject("stations")
    val stationNames = stations.keys().asSequence().toList()
    val segmentNames = prompts.keys().asSequence().filter { it != "Custom Segment" }.toList() + "Custom Segment"

    fun segment(title: String) = StationSegment(
        name = if (title == "Custom Segment") "" else title,
        templateId = title, instructions = prompts.getString(title)
    )

    fun station(title: String): StationProfile {
        val entry = stations.getJSONObject(title)
        val rows = entry.getJSONArray("lineup")
        return StationProfile(name = title, minutes = entry.getInt("minutes"),
            instructions = entry.getString("instructions"), segments = List(rows.length()) { index ->
                val row = rows.getJSONArray(index)
                segment(row.getString(0)).copy(durationSeconds = row.getInt(1))
            })
    }
}
