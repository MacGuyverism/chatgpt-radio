package com.macguyverism.briefsona

import androidx.compose.foundation.gestures.detectDragGesturesAfterLongPress
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.positionInRoot
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import kotlin.math.abs

private fun durationText(seconds: Int) = "${seconds / 60}:${(seconds % 60).toString().padStart(2, '0')}"

@Composable
internal fun Chevron() {
    Text("›", Modifier.clearAndSetSemantics { }, color = MaterialTheme.colorScheme.primary,
        style = MaterialTheme.typography.headlineSmall)
}

@Composable
private fun TimeRemaining(budget: Airtime) {
    val message = when {
        budget.remaining < 0 -> "${durationText(-budget.remaining)} over target"
        budget.automaticCount == 0 -> "${durationText(budget.remaining)} remaining"
        else -> "${durationText(budget.remaining)} remaining for ${budget.automaticCount} automatic " +
            if (budget.automaticCount == 1) "segment" else "segments"
    }
    Text(message, color = if (budget.remaining < budget.automaticCount) MaterialTheme.colorScheme.error
        else MaterialTheme.colorScheme.primary)
}

@Composable
internal fun SegmentLineup(profile: StationProfile, openSegment: (StationSegment) -> Unit,
    edit: (StationProfile) -> Unit, saving: Boolean, saveLineup: () -> Unit) {
    val colors = MaterialTheme.colorScheme
    val budget = profile.airtime()
    val centers = remember { mutableMapOf<String, Float>() }
    Text(profile.name, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
    Row(verticalAlignment = Alignment.CenterVertically) {
        Text("${profile.minutes} minutes · ${profile.segments.size} segments", Modifier.weight(1f))
        Text("${profile.segments.count { it.enabled }} enabled", color = green)
    }
    TimeRemaining(budget)
    profile.segments.forEachIndexed { index, segment ->
        key(segment.id) {
            val custom = index in 1 until profile.segments.lastIndex
            var menu by remember { mutableStateOf(false) }
            var dragging by remember { mutableStateOf(false) }
            fun move(to: Int) {
                if (custom && to in 1 until profile.segments.lastIndex && index != to) {
                    edit(profile.copy(segments = profile.segments.toMutableList().apply { add(to, removeAt(index)) }))
                }
                menu = false
            }
            Card(onClick = { openSegment(segment) }, enabled = !saving, modifier = Modifier.fillMaxWidth()
                .onGloballyPositioned { centers[segment.id] = it.positionInRoot().y + it.size.height / 2f },
                colors = CardDefaults.cardColors(containerColor = if (dragging) colors.primary.copy(alpha = .2f) else colors.surface)) {
                Row(Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (custom) {
                        Box {
                            IconButton(onClick = { menu = true }, enabled = !saving, modifier = Modifier
                                .semantics { contentDescription = "Reorder or remove ${segment.name}" }
                                .pointerInput(profile.segments, saving) {
                                    if (saving) return@pointerInput
                                    var offset = 0f
                                    detectDragGesturesAfterLongPress(
                                        onDragStart = { dragging = true; offset = 0f },
                                        onDragCancel = { dragging = false },
                                        onDragEnd = {
                                            dragging = false
                                            val target = (centers[segment.id] ?: 0f) + offset
                                            (1 until profile.segments.lastIndex).minByOrNull { i ->
                                                abs((centers[profile.segments[i].id] ?: Float.POSITIVE_INFINITY) - target)
                                            }?.let(::move)
                                        },
                                        onDrag = { change, delta -> change.consume(); offset += delta.y }
                                    )
                                }) { Text("⠿") }
                            DropdownMenu(menu, { menu = false }) {
                                DropdownMenuItem(text = { Text("Move up") }, enabled = index > 1, onClick = { move(index - 1) })
                                DropdownMenuItem(text = { Text("Move down") }, enabled = index < profile.segments.lastIndex - 1,
                                    onClick = { move(index + 1) })
                                DropdownMenuItem(text = { Text("Remove") }, onClick = {
                                    menu = false
                                    edit(profile.copy(segments = profile.segments - segment))
                                })
                            }
                        }
                    } else {
                        Box(Modifier.size(48.dp), contentAlignment = Alignment.Center) { Text("🔒") }
                    }
                    Column(Modifier.weight(1f)) {
                        Text(segment.name, style = MaterialTheme.typography.titleMedium)
                        val estimate = budget.estimates[segment.id]
                        Text(if (estimate == null) "Disabled" else
                            "${durationText(estimate)} · ${if (!custom) "Pinned" else if (segment.durationSeconds == null) "Automatic" else "Set time"}",
                            style = MaterialTheme.typography.bodySmall, color = colors.onSurfaceVariant)
                    }
                    if (custom) {
                        FilterChip(selected = segment.randomPosition, enabled = !saving,
                            onClick = { edit(profile.withSegment(segment.copy(randomPosition = !segment.randomPosition))) },
                            label = { Text(if (segment.randomPosition) "Random" else "Fixed") },
                            modifier = Modifier.semantics { contentDescription = "Position for ${segment.name}" })
                    }
                    if (segment.enabled) Text("✓", color = green)
                    Chevron()
                }
            }
        }
    }
    OutlinedButton(onClick = { openSegment(StationSegment(name = "")) }, modifier = Modifier.fillMaxWidth(),
        enabled = !saving && profile.canAddSegment) { Text("+ Add segment") }
    Text("Drag to set the lineup. Each broadcast shuffles only the segments marked Random.",
        style = MaterialTheme.typography.bodySmall, color = colors.onSurfaceVariant)
    Button(onClick = saveLineup, modifier = Modifier.fillMaxWidth(), enabled = !saving) { Text("Save changes") }
}

@Composable
internal fun EditSegment(segment: StationSegment, profile: StationProfile, pinned: Boolean, saving: Boolean,
    openSoundBites: (() -> Unit)?, update: (StationSegment) -> Unit, onSave: () -> Unit) {
    val budget = profile.airtime()
    val estimate = budget.estimates[segment.id] ?: 0
    val fixed = profile.fixedSeconds(segment)
    val automatic = fixed == null
    val maximum = if (segment.enabled) {
        (fixed ?: 0) + budget.remaining - budget.automaticCount + (if (automatic) 1 else 0)
    } else profile.minutes * 60
    val lastStop = maximum.coerceIn(0, 3600) / 15 * 15
    Panel {
        OutlinedTextField(segment.name, { update(segment.copy(name = it)) }, enabled = !saving,
            label = { RequiredNameLabel("Segment name") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(if (pinned) "Always enabled" else "Enabled", Modifier.weight(1f))
            Switch(checked = segment.enabled, enabled = !pinned && !saving,
                onCheckedChange = { update(segment.copy(enabled = it)) })
        }
        HorizontalDivider()
        ReporterAssignment(segment.reporterId) { update(segment.copy(reporterId = it)) }
        OutlinedTextField(segment.stationOverride, { update(segment.copy(stationOverride = it)) },
            label = { Text("Station-specific instructions") }, modifier = Modifier.fillMaxWidth())
        if (segment.definitionId != segment.id) {
            TextButton(onClick = { update(segment.copy(definitionId = segment.id)) }) { Text("Make independent copy") }
        }
        OutlinedTextField(segment.instructions, { update(segment.copy(instructions = it)) }, enabled = !saving,
            label = { Text("Content instructions") }, minLines = 3, modifier = Modifier.fillMaxWidth())
        if (!pinned) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                FilterChip(automatic, { update(segment.copy(durationSeconds = null)) },
                    enabled = !saving, label = { Text("Automatic") })
                FilterChip(!automatic, { if (automatic) update(segment.copy(durationSeconds = (((estimate + 7) / 15) * 15).coerceIn(15, lastStop))) },
                    enabled = !saving && lastStop >= 15, label = { Text("Set time") })
            }
        }
        if (fixed != null) {
            if (lastStop > 15) {
                DurationSlider("Approximate time", fixed, 15..lastStop, lastStop / 15 - 2, !saving,
                    format = ::durationText) { seconds ->
                    update(segment.copy(durationSeconds = seconds))
                }
            } else {
                Text("Approximate time · ${durationText(fixed)}")
                if (lastStop == 15 && fixed != 15) {
                    TextButton(onClick = { update(segment.copy(durationSeconds = 15)) }, enabled = !saving) {
                        Text("Set to ${durationText(15)}")
                    }
                }
            }
        } else if (segment.enabled) {
            Text("Approximate time · ${durationText(estimate)}")
        }
        TimeRemaining(budget)
        HorizontalDivider()
        if (!pinned) PreferredSources(segment, saving, update)
        OutlinedButton(onClick = { openSoundBites?.invoke() }, enabled = !saving && openSoundBites != null,
            modifier = Modifier.fillMaxWidth()) {
            val cue = segment.cue
            Text(when {
                cue == null -> "Sound bite"
                cue.startsWith("file:") -> "Sound bite · Imported audio"
                else -> "Sound bite · ${bundledCueTitle(cue.removePrefix("bundled:"))}"
            })
        }
    }
    Button(onClick = onSave, enabled = !saving && segment.name.isNotBlank() && (fixed == null || fixed in 1..3600)
        && budget.remaining >= budget.automaticCount, modifier = Modifier.fillMaxWidth()) { Text("Save segment") }
}

@Composable
private fun PreferredSources(segment: StationSegment, saving: Boolean, update: (StationSegment) -> Unit) {
    val context = androidx.compose.ui.platform.LocalContext.current
    var open by remember { mutableStateOf(false) }
    var sources by remember { mutableStateOf(emptyList<String>()) }
    var message by remember { mutableStateOf("") }
    TextButton(onClick = { open = true }, enabled = !saving) {
        Text("Preferred sources · ${segment.endpointIds.size}/5")
    }
    if (!open) return
    LaunchedEffect(Unit) {
        message = "Loading sources…"
        try {
            sources = kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
                StationBackupApi(context, BuildConfig.STATION_BACKUP_ORIGIN, BuildConfig.STATION_BACKUP_KEY).availableSources()
            }
            message = if (sources.isEmpty()) "No approved sources have current facts." else ""
        } catch (cancel: kotlinx.coroutines.CancellationException) {
            throw cancel
        } catch (_: Exception) {
            message = "Could not load sources."
        }
    }
    AlertDialog(onDismissRequest = { open = false }, title = { Text("Preferred sources") },
        text = {
            androidx.compose.foundation.lazy.LazyColumn {
                if (message.isNotEmpty()) item { Text(message) }
                (segment.endpointIds + sources).distinct().forEach { id ->
                    item(key = id) {
                        val selected = id in segment.endpointIds
                        FilterChip(selected, onClick = {
                            update(segment.copy(endpointIds = if (selected) segment.endpointIds - id else segment.endpointIds + id))
                        }, enabled = selected || segment.endpointIds.size < 5, label = { Text(id) })
                    }
                }
            }
        }, confirmButton = { TextButton(onClick = { open = false }) { Text("Done") } })
}
