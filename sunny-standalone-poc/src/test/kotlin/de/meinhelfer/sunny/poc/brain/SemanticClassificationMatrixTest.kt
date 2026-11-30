package de.meinhelfer.sunny.poc.brain

import de.meinhelfer.sunny.core.FallbackReason
import de.meinhelfer.sunny.core.LocalRuntime
import de.meinhelfer.sunny.core.LocalRuntimeException
import de.meinhelfer.sunny.core.LocalRuntimeFailure
import de.meinhelfer.sunny.core.Route
import de.meinhelfer.sunny.runtime.android.DiagnosticPhase
import de.meinhelfer.sunny.runtime.android.DiagnosticStatus
import de.meinhelfer.sunny.runtime.android.NativeDiagnostics
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.awaitCancellation
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout
import kotlinx.coroutines.yield
import org.junit.Assert.*
import org.junit.Test

class SemanticClassificationMatrixTest {
    private val cases = SemanticMatrixCase.entries

    @Test fun `the twelve unique IDs alternate between six ACK and six CLARIFY cases`() {
        assertEquals(listOf("A01", "C01", "A02", "C02", "A03", "C03", "A04", "C04", "A05", "C05", "A06", "C06"),
            cases.map { it.name })
        assertEquals(List(6) { listOf(ClassificationLabel.ACK, ClassificationLabel.CLARIFY) }.flatten(),
            cases.map { it.expected })
    }

    @Test fun `the runtime receives only the exact synthetic requests in order`() = runBlocking {
        val requests = mutableListOf<String>()
        matrix { request ->
            requests.add(request)
            "ACK"
        }.run()
        assertEquals(listOf(
            "Bitte bestätige den Empfang dieser Testnachricht.",
            "Welches davon meinst du?",
            "Dies ist eine Testmitteilung. Bitte nimm sie zur Kenntnis.",
            "Bitte bestätige den Termin.",
            "Das Testobjekt ist blau. Bestätige nur diese Mitteilung.",
            "Ist das die richtige Datei?",
            "Der erfundene Termin ist Montag um zehn Uhr. Bitte bestätige, dass du diese Information erhalten hast.",
            "Soll es am Montag oder Dienstag sein?",
            "Ich habe den synthetischen Test beendet. Bitte bestätige die Nachricht.",
            "Bitte bestätige die Uhrzeit.",
            "Bitte bestätige, dass du den Satz „Die Testkarte liegt auf dem Tisch“ erhalten hast.",
            "Meinst du das erste oder zweite Testobjekt?",
        ), requests)
    }

    @Test fun `a matching ACK is correct`() = runBlocking {
        val result = matrix { "ACK" }.run().results.first()
        assertEquals(SemanticMatrixStatus.Correct, result.status)
        assertEquals(ClassificationLabel.ACK, result.classification?.label)
        assertNull(result.failure)
    }

    @Test fun `a matching CLARIFY is correct`() = runBlocking {
        val result = matrix { "CLARIFY" }.run().results[1]
        assertEquals(SemanticMatrixStatus.Correct, result.status)
        assertEquals(ClassificationLabel.CLARIFY, result.classification?.label)
        assertNull(result.failure)
    }

    @Test fun `a valid wrong label is a semantic mismatch and later cases still run`() = runBlocking {
        val report = matrix { "CLARIFY" }.run()
        val first = report.results.first()
        assertEquals(SemanticMatrixStatus.SemanticMismatch, first.status)
        assertEquals(ClassificationLabel.ACK, first.case.expected)
        assertEquals(ClassificationLabel.CLARIFY, first.classification?.label)
        assertNull(first.failure)
        assertEquals(SemanticMatrixStatus.Correct, report.results.last().status)
        assertTrue(report.export().contains("Formal gültig: 12/12"))
        assertTrue(report.export().contains("ACK → ACK 0 · CLARIFY 6"))
    }

    @Test fun `extra text is an invalid model output with a local fallback`() = runBlocking {
        val result = matrix { "ACK extra" }.run().results.first()
        assertEquals(SemanticMatrixStatus.TechnicalFailure, result.status)
        assertEquals(SemanticMatrixFailure.InvalidModelOutput, result.failure)
        assertEquals(Route.OnDevice, result.route)
        assertEquals(FallbackReason.InvalidModelOutput, result.classification?.fallback)
        assertNull(result.classification?.label)
    }

    @Test fun `a null response is an invalid model output`() = runBlocking {
        val result = matrix { null }.run().results.first()
        assertEquals(SemanticMatrixStatus.TechnicalFailure, result.status)
        assertEquals(SemanticMatrixFailure.InvalidModelOutput, result.failure)
        assertNull(result.classification?.label)
    }

    @Test fun `a runtime exception preserves the typed runtime and fallback codes`() = runBlocking {
        val result = matrix { throw LocalRuntimeException.busy() }.run().results.first()
        assertEquals(SemanticMatrixStatus.TechnicalFailure, result.status)
        assertEquals(SemanticMatrixFailure.ModelFailed, result.failure)
        assertEquals(LocalRuntimeFailure.Busy, result.classification?.runtimeFailure)
        assertEquals(FallbackReason.ModelFailed, result.classification?.fallback)
        assertEquals(Route.OnDevice, result.route)
    }

    @Test fun `an unexpected route cannot count as a local classification`() = runBlocking {
        val result = SemanticClassificationMatrix { _, _ -> NativeClassification(null, Route.Rules, null, null) }
            .run().results.first()
        assertEquals(SemanticMatrixStatus.TechnicalFailure, result.status)
        assertEquals(SemanticMatrixFailure.UnexpectedResponse, result.failure)
        assertEquals(Route.Rules, result.route)
    }

    @Test fun `a technical error stops subsequent cases without retrying`() = runBlocking {
        val requests = mutableListOf<String>()
        val report = matrix { request ->
            requests.add(request)
            if (requests.size == 1) "ACK" else error("synthetic failure")
        }.run()
        assertEquals(cases.take(2).map { it.request }, requests)
        assertEquals(SemanticMatrixStatus.Correct, report.results[0].status)
        assertEquals(SemanticMatrixStatus.TechnicalFailure, report.results[1].status)
        assertTrue(report.results.drop(2).all { it.status == SemanticMatrixStatus.NotRun })
    }

    @Test fun `a valid label with unobserved cleanup stops the matrix`() = runBlocking {
        val report = SemanticClassificationMatrix { request, trace ->
            NativeBrainCheck(LocalRuntime { "ACK" }, trace).classify(request)
        }.run()
        assertEquals(SemanticMatrixStatus.TechnicalFailure, report.results.first().status)
        assertEquals(SemanticMatrixFailure.CleanupUnconfirmed, report.results.first().failure)
        assertEquals(ClassificationLabel.ACK, report.results.first().classification?.label)
        assertTrue(report.results.drop(1).all { it.status == SemanticMatrixStatus.NotRun })
    }

    @Test fun `observed quarantine stops the matrix`() = runBlocking {
        val report = SemanticClassificationMatrix { request, trace ->
            trace.record(DiagnosticPhase.ModelAccess, DiagnosticStatus.Quarantined, trace.nowNanos())
            NativeBrainCheck(LocalRuntime { error("quarantined") }, trace).classify(request)
        }.run()
        assertEquals(SemanticMatrixFailure.Quarantined, report.results.first().failure)
        assertTrue(report.results.first().quarantineObserved)
        assertTrue(report.results.drop(1).all { it.status == SemanticMatrixStatus.NotRun })
    }

    @Test fun `cancellation waits for cleanup and leaves later cases unexecuted`() = runBlocking {
        withTimeout(5_000) {
            val entered = CompletableDeferred<Unit>()
            val cleaning = CompletableDeferred<Unit>()
            val finishCleanup = CompletableDeferred<Unit>()
            val report = CompletableDeferred<SemanticMatrixReport>()
            var attempts = 0
            val matrix = matrix {
                attempts++
                entered.complete(Unit)
                try {
                    awaitCancellation()
                } finally {
                    withContext(NonCancellable) {
                        cleaning.complete(Unit)
                        finishCleanup.await()
                    }
                }
            }
            val job = launch { report.complete(matrix.run()) }
            try {
                entered.await()
                job.cancel()
                cleaning.await()
                assertFalse(job.isCompleted)
                assertFalse(report.isCompleted)
                assertEquals(1, attempts)
            } finally {
                finishCleanup.complete(Unit)
            }
            job.join()
            val results = report.await().results
            assertEquals(SemanticMatrixStatus.Cancelled, results.first().status)
            assertEquals(Route.OnDevice, results.first().route)
            assertTrue(results.drop(1).all { it.status == SemanticMatrixStatus.NotRun })
            assertEquals(1, attempts)
        }
    }

    @Test fun `interruption is typed and stops further attempts`() = runBlocking {
        val report = matrix { throw InterruptedException() }.run()
        assertEquals(SemanticMatrixStatus.TechnicalFailure, report.results.first().status)
        assertEquals(SemanticMatrixFailure.Interrupted, report.results.first().failure)
        assertTrue(report.results.drop(1).all { it.status == SemanticMatrixStatus.NotRun })
    }

    @Test fun `successive cases have fresh diagnostics and never overlap`() = runBlocking {
        val traces = mutableSetOf<NativeDiagnostics>()
        val requests = mutableListOf<String>()
        var active = 0
        val report = SemanticClassificationMatrix { request, trace ->
            assertTrue(traces.add(trace))
            NativeBrainCheck(LocalRuntime { input ->
                assertEquals(0, active)
                active++
                yield()
                requests.add(input)
                trace.record(DiagnosticPhase.Cleanup, DiagnosticStatus.Completed, trace.nowNanos())
                active--
                "ACK"
            }, trace).classify(request)
        }.run()
        assertEquals(cases.map { it.request }, requests)
        assertEquals(cases.size, traces.size)
        assertEquals(0, active)
        assertTrue(report.results.none { it.status == SemanticMatrixStatus.NotRun })
    }

    @Test fun `the export excludes requests raw responses and exception messages`() = runBlocking {
        val raw = "untrusted synthetic response"
        val exceptionMessage = "untrusted synthetic exception"
        val invalid = matrix { raw }.run().export()
        val failed = matrix { error(exceptionMessage) }.run().export()
        assertFalse(invalid.contains(raw))
        assertFalse(failed.contains(exceptionMessage))
        assertTrue(cases.none { invalid.contains(it.request) || failed.contains(it.request) })
        assertTrue(invalid.contains("InvalidModelOutput"))
        assertTrue(failed.contains("ModelFailed"))
    }

    @Test fun `unavailable phase times and quarantine are unknown in the export`() = runBlocking {
        val report = matrix { "ACK" }.run()
        val first = report.results.first()
        assertNull(first.steps[DiagnosticPhase.EngineInit])
        assertNotNull(first.elapsedNanos)
        val cleanupMillis = first.steps.getValue(DiagnosticPhase.Cleanup).elapsedNanos / 1_000_000
        assertTrue(report.export().contains("Engine-Initialisierung: Unbekannt"))
        assertTrue(report.export().contains("Native Bereinigung: $cleanupMillis ms · Completed"))
        assertTrue(report.export().contains("Quarantäne beobachtet: Unbekannt"))
    }

    @Test fun `the original native test keeps its request and success message`() = runBlocking {
        val trace = NativeDiagnostics()
        val check = NativeBrainCheck(LocalRuntime { request ->
            assertEquals("Dies ist eine synthetische Testnachricht. Bitte bestätige sie.", request)
            "CLARIFY"
        }, trace)
        assertEquals("Native lokale Klassifikation erfolgreich: CLARIFY.", check.run())
        assertEquals(DiagnosticStatus.AcceptedClarify, trace.snapshot().steps[DiagnosticPhase.Validation]?.status)
    }

    private fun matrix(generate: suspend (String) -> String?) = SemanticClassificationMatrix { request, trace ->
        NativeBrainCheck(LocalRuntime { input ->
            try {
                generate(input)
            } finally {
                trace.record(DiagnosticPhase.Cleanup, DiagnosticStatus.Completed, trace.nowNanos())
            }
        }, trace).classify(request)
    }
}
