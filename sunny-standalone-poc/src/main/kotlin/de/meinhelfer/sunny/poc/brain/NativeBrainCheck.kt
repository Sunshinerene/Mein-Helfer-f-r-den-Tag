package de.meinhelfer.sunny.poc.brain

import de.meinhelfer.sunny.core.*
import de.meinhelfer.sunny.runtime.android.DiagnosticPhase
import de.meinhelfer.sunny.runtime.android.DiagnosticStatus
import de.meinhelfer.sunny.runtime.android.LiteRtModelBackend
import de.meinhelfer.sunny.runtime.android.NativeDiagnostics
import java.io.File
import java.io.IOException

internal class NativeBrainCheck(
    private val runtime: LocalRuntime,
    private val diagnostics: NativeDiagnostics? = null,
) {
    suspend fun run(): String = when (
        classify("Dies ist eine synthetische Testnachricht. Bitte bestätige sie.").label
    ) {
        ClassificationLabel.ACK -> "Native lokale Klassifikation erfolgreich: ACK."
        ClassificationLabel.CLARIFY -> "Native lokale Klassifikation erfolgreich: CLARIFY."
        null -> "Nativer Test nicht bestanden. Keine gültige lokale Klassifikation."
    }

    suspend fun classify(text: String): NativeClassification {
        var validationStarted: Long? = null
        var runtimeFailure: LocalRuntimeFailure? = null
        val observedRuntime = LocalRuntime { input ->
            try {
                if (diagnostics == null) runtime.generate(input) else {
                    diagnostics.measure(DiagnosticPhase.Runtime) { runtime.generate(input) }
                        .also { validationStarted = diagnostics.nowNanos() }
                }
            } catch (failure: LocalRuntimeException) {
                runtimeFailure = failure.failure
                throw failure
            }
        }
        val routing = RoutingPolicy { type, context ->
            diagnostics?.measure(DiagnosticPhase.Routing, { route ->
                when (route) {
                    Route.OnDevice -> DiagnosticStatus.OnDevice
                    Route.Rules -> DiagnosticStatus.Rules
                    Route.Online -> DiagnosticStatus.Online
                    Route.Unavailable -> DiagnosticStatus.Unavailable
                }
            }) { SunnyRouting.choose(type, context) } ?: SunnyRouting.choose(type, context)
        }
        val response = SunnyOrchestrator(routing = routing, localRuntime = observedRuntime).respond(
            SunnyRequest(
                type = RequestType.Language,
                text = text,
                routingContext = RoutingContext(localReady = true),
            ),
        )
        val completed = response as? SunnyResponse.Completed
        val label = completed?.takeIf { it.selectedRoute == Route.OnDevice && it.fallback == null }
            ?.let {
                when (it.reply) {
                    Reply.LocalAcknowledgement -> ClassificationLabel.ACK
                    Reply.LocalClarification -> ClassificationLabel.CLARIFY
                    else -> null
                }
            }
        val status = when (label) {
            ClassificationLabel.ACK -> DiagnosticStatus.AcceptedAck
            ClassificationLabel.CLARIFY -> DiagnosticStatus.AcceptedClarify
            null -> if (completed?.fallback == FallbackReason.InvalidModelOutput) DiagnosticStatus.Rejected
                else DiagnosticStatus.Unknown
        }
        validationStarted?.let { diagnostics?.record(DiagnosticPhase.Validation, status, it) }
        return NativeClassification(label, completed?.selectedRoute, completed?.fallback, runtimeFailure)
    }

    companion object {
        fun create(model: File, cache: File, diagnostics: NativeDiagnostics): NativeBrainCheck {
            val runtime = diagnostics.measure(DiagnosticPhase.Preparation) {
                if (!cache.isDirectory && !cache.mkdirs()) throw IOException("Modellcache nicht verfügbar.")
                val backend = LiteRtModelBackend(model, cache, diagnostics)
                ManagedLocalRuntime(backend, 120_000_000_000L)
            }
            return NativeBrainCheck(runtime, diagnostics)
        }
    }
}
