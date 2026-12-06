package com.macguyverism.briefsona

import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class PortableReporterTest {
    private val reporter = JSONObject("""{"name":"Local reporter","voice":"Nova","appearance":{"id":"avatar_011"},"Humor":75,"speaking_speed":1.1}""")

    @Test fun portableProfilePreservesAppearanceVoiceAndTraits() {
        val received = readPortableReporter(portableReporter(reporter))
        assertTrue(reporter.similar(received))
    }

    @Test fun legacyFilesRequireOriginalPhrase() {
        val file = sealReporter(reporter, "old phrase")
        assertThrows(IllegalArgumentException::class.java) { readPortableReporter(file) }
        assertTrue(reporter.similar(openReporter(file, "old phrase")))
    }

    @Test fun rejectsUnknownVersionAndInvalidVoice() {
        val file = portableReporter(reporter)
        file[3] = 9
        assertThrows(IllegalArgumentException::class.java) { readPortableReporter(file) }
        assertThrows(IllegalArgumentException::class.java) {
            readPortableReporter(portableReporter(reporter.put("voice", "unknown")))
        }
    }
}
