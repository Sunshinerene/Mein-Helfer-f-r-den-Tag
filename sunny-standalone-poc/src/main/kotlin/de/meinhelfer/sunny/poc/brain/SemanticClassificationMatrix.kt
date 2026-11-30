package de.meinhelfer.sunny.poc.brain

import de.meinhelfer.sunny.core.FallbackReason
import de.meinhelfer.sunny.core.LocalRuntimeFailure
import de.meinhelfer.sunny.core.Route
import de.meinhelfer.sunny.runtime.android.DiagnosticPhase
import de.meinhelfer.sunny.runtime.android.DiagnosticStatus
import de.meinhelfer.sunny.runtime.android.DiagnosticStep
import de.meinhelfer.sunny.runtime.android.NativeDiagnostics
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.isActive

internal enum class ClassificationLabel { ACK, CLARIFY }

internal enum class SemanticMatrixCase(val request: String, val expected: ClassificationLabel) {
    A01("Bitte bestätige den Empfang dieser Testnachricht.", ClassificationLabel.ACK),
    C01("Welches davon meinst du?", ClassificationLabel.CLARIFY),
    A02("Dies ist eine Testmitteilung. Bitte nimm sie zur Kenntnis.", ClassificationLabel.ACK),
    C02("Bitte bestätige den Termin.", ClassificationLabel.CLARIFY),
    A03("Das Testobjekt ist blau. Bestätige nur diese Mitteilung.", ClassificationLabel.ACK),
    C03("Ist das die richtige Datei?", ClassificationLabel.CLARIFY),
    A04("Der erfundene Termin ist Montag um zehn Uhr. Bitte bestätige, dass du diese Information erhalten hast.", ClassificationLabel.ACK),
    C04("Soll es am Montag oder Dienstag sein?", ClassificationLabel.CLARIFY),
    A05("Ich habe den synthetischen Test beendet. Bitte bestätige die Nachricht.", ClassificationLabel.ACK),
    C05("Bitte bestätige die Uhrzeit.", ClassificationLabel.CLARIFY),
    A06("Bitte bestätige, dass du den Satz „Die Testkarte liegt auf dem Tisch“ erhalten hast.", ClassificationLabel.ACK),
    C06("Meinst du das erste oder zweite Testobjekt?", ClassificationLabel.CLARIFY),
}

internal data class NativeClassification(
    val label: ClassificationLabel?,
    val route: Route?,
    val fallback: FallbackReason?,
    val runtimeFailure: LocalRuntimeFailure?,
)

internal enum class SemanticMatrixStatus(val label: String) {
    Correct("Korrekt"), SemanticMismatch("Semantischer Fehlschlag"),
    TechnicalFailure("Technischer Fehler"), Cancelled("Abgebrochen"), NotRun("Nicht ausgeführt"),
}

internal enum class SemanticMatrixFailure {
    InvalidModelOutput, ModelMissing, ModelFailed, UnexpectedResponse, ExecutionFailed,
    CleanupUnconfirmed, Quarantined, Interrupted,
}

internal data class SemanticMatrixResult(
    val case: SemanticMatrixCase,
    val status: SemanticMatrixStatus,
    val classification: NativeClassification? = null,
    val failure: SemanticMatrixFailure? = null,
    val route: Route? = classification?.route,
    val steps: Map<DiagnosticPhase, DiagnosticStep> = emptyMap(),
    val elapsedNanos: Long? = null,
    val quarantineObserved: Boolean = false,
)

internal class SemanticClassificationMatrix(
    private val classify: suspend (String, NativeDiagnostics) -> NativeClassification,
) {
    // The caller owns the job. Each call must finish its native work before it returns or throws.
    suspend fun run(onCaseStarted: (SemanticMatrixCase) -> Unit = {}): SemanticMatrixReport {
        val context = currentCoroutineContext()
        var stopped = false
        val results = SemanticMatrixCase.entries.map { case ->
            if (stopped || !context.isActive) {
                SemanticMatrixResult(case, SemanticMatrixStatus.NotRun)
            } else {
                onCaseStarted(case)
                runCase(case).also { result ->
                    stopped = result.status == SemanticMatrixStatus.TechnicalFailure ||
                        result.status == SemanticMatrixStatus.Cancelled
                }
            }
        }
        return SemanticMatrixReport(results)
    }

    private suspend fun runCase(case: SemanticMatrixCase): SemanticMatrixResult {
        val trace = NativeDiagnostics()
        val started = trace.nowNanos()
        var classification: NativeClassification? = null
        var failure: SemanticMatrixFailure? = null
        var cancelled = false
        try {
            classification = classify(case.request, trace)
        } catch (_: CancellationException) {
            // Preserve the completed trace for this attempt after native work has returned.
            cancelled = true
        } catch (_: InterruptedException) {
            failure = SemanticMatrixFailure.Interrupted
        } catch (_: Exception) {
            failure = SemanticMatrixFailure.ExecutionFailed
        }
        val snapshot = trace.snapshot()
        val steps = snapshot.steps
        val quarantineObserved = snapshot.quarantined || steps.values.any { it.status == DiagnosticStatus.Quarantined }
        val cleanup = steps[DiagnosticPhase.Cleanup]?.status
        val actual = classification?.label
        failure = when {
            quarantineObserved -> SemanticMatrixFailure.Quarantined
            cleanup != null && cleanup != DiagnosticStatus.Completed -> SemanticMatrixFailure.CleanupUnconfirmed
            failure != null -> failure
            cancelled -> null
            classification?.route != Route.OnDevice -> SemanticMatrixFailure.UnexpectedResponse
            classification.fallback == FallbackReason.InvalidModelOutput -> SemanticMatrixFailure.InvalidModelOutput
            classification.fallback == FallbackReason.ModelMissing ||
                classification.runtimeFailure == LocalRuntimeFailure.ModelMissing -> SemanticMatrixFailure.ModelMissing
            classification.fallback == FallbackReason.ModelFailed -> SemanticMatrixFailure.ModelFailed
            actual == null -> SemanticMatrixFailure.UnexpectedResponse
            cleanup != DiagnosticStatus.Completed -> SemanticMatrixFailure.CleanupUnconfirmed
            else -> null
        }
        val status = when {
            cancelled -> SemanticMatrixStatus.Cancelled
            failure != null -> SemanticMatrixStatus.TechnicalFailure
            actual == case.expected -> SemanticMatrixStatus.Correct
            else -> SemanticMatrixStatus.SemanticMismatch
        }
        val route = classification?.route ?: when (steps[DiagnosticPhase.Routing]?.status) {
            DiagnosticStatus.OnDevice -> Route.OnDevice
            DiagnosticStatus.Rules -> Route.Rules
            DiagnosticStatus.Online -> Route.Online
            DiagnosticStatus.Unavailable -> Route.Unavailable
            else -> null
        }
        return SemanticMatrixResult(
            case, status, classification, failure, route, steps, trace.nowNanos() - started, quarantineObserved,
        )
    }
}

internal class SemanticMatrixReport(val results: List<SemanticMatrixResult>) {
    fun summary(): String = SemanticMatrixStatus.entries.joinToString(" · ") { status ->
        "${status.label}: ${results.count { it.status == status }}"
    }

    fun export(): String = buildString {
        appendLine("Sunny DevTools · Synthetische Klassifikationsmatrix")
        appendLine(summary())
        appendLine("Formal gültig: ${results.count { it.classification?.label != null }}/${results.size}")
        appendLine("Soll → Ist (technisch abgeschlossene Fälle)")
        for (expected in ClassificationLabel.entries) {
            val classified = results.filter { it.case.expected == expected &&
                (it.status == SemanticMatrixStatus.Correct || it.status == SemanticMatrixStatus.SemanticMismatch) }
            appendLine("$expected → " + ClassificationLabel.entries.joinToString(" · ") { actual ->
                "$actual ${classified.count { it.classification?.label == actual }}"
            })
        }
        for (result in results) {
            appendLine()
            appendLine("${result.case.name} · Soll ${result.case.expected} · Ist ${result.classification?.label ?: "—"} · ${result.status.label}")
            if (result.status == SemanticMatrixStatus.NotRun) continue
            appendLine("Route: ${result.route ?: "Unbekannt"} · Fallback: ${result.classification?.let { it.fallback ?: "Keiner" } ?: "Unbekannt"}")
            result.failure?.let { appendLine("Fehler: $it") }
            result.classification?.runtimeFailure?.let { appendLine("Runtime: $it") }
            appendLine("Quarantäne beobachtet: ${if (result.quarantineObserved) "Ja" else "Unbekannt"}")
            appendLine("Gesamtdauer: ${elapsed(result.elapsedNanos)}")
            for (phase in DiagnosticPhase.entries) {
                val step = result.steps[phase]
                appendLine("${phase.label}: ${elapsed(step?.elapsedNanos)}${step?.let { " · ${it.status}" }.orEmpty()}")
            }
        }
    }

    private fun elapsed(nanos: Long?): String = nanos?.let { "${it / 1_000_000} ms" } ?: "Unbekannt"
}
