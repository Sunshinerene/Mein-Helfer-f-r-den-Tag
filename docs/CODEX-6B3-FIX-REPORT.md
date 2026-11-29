# CODEX-6B.3-FIX – Native Antwortnormalisierung

## Befund und Basis

Der vom Owner dokumentierte Flugmodus-Lauf mit Sunny Brain v0.4.1 erzeugte binnen 1952 ms einen einzelnen Textteil. Die lokale Vorschau zeigte `CLARIFY\n` und der Core lehnte die Klassifikation ab. Die Vorschau stellt einen tatsächlichen LF und die literale Zeichenfolge Backslash-n gleich dar. Die exakten Gerätebytes und die Reproduzierbarkeit sind offen.

- Arbeitsauftrag und Ausführungsfreigabe auf `entwicklung/sunny-2` bei `4338302036fcffaebe7a58de4e147f7881a42a57`. Der nachfolgende Integrationscommit `d858a1f6465699a6ee210d4f5efb73b9ac2ac0ac` ergänzt ausschließlich WORK-02-Dokumentation und enthält denselben Arbeitsauftrag.
- Implementierungs- und PR-Basis `entwicklung/sunny-v04-brain` bei `7650797292821eea89adb7504563cf124e525d8c`. Arbeitsbranch `codex/sunny-brain-native-lf-fix`.

## Änderung und Schutzfälle

In `LiteRtModelBackend.Session.generate` wird das Ergebnis nach erfolgreicher Rückkehr von `nativeReply` ausgewertet. Dessen Checkpoints und native Bereinigung laufen davor. Der Adapter ersetzt ausschließlich `ACK` + U+000A durch `ACK` und `CLARIFY` + U+000A durch `CLARIFY`. Jede sonstige Rückgabe wird einschließlich `null` durchgereicht. Der Core akzeptiert weiterhin exakt die beiden Klassifikationstokens. Die lokale Vorschau entsteht aus der ursprünglichen Ausgabe vor der Normalisierung und der Berichtsexport enthält nur Diagnosemetadaten.

Die vier freigegebenen Pfade sind die einzige Änderung.

| Pfad | Inhalt |
| --- | --- |
| `sunny-runtime-android/src/main/kotlin/de/meinhelfer/sunny/runtime/android/LiteRtModelBackend.kt` | Zwei exakte Zuordnungen nach `nativeReply` |
| `sunny-runtime-android/src/test/kotlin/de/meinhelfer/sunny/runtime/android/LiteRtModelBackendTest.kt` | Vier zusätzliche Tests für Adapter und Core sowie Legacy und Importprobe |
| `sunny-runtime-android/src/test/kotlin/de/meinhelfer/sunny/runtime/android/NativeDiagnosticsTest.kt` | Vier zusätzliche Tests für Rohvorschau, strukturierte Ausgabe, Cleanup/Quarantäne und Deadline |
| `docs/CODEX-6B3-FIX-REPORT.md` | Ergebnisbericht |

Der Scope-Abgleich gegen den Basiscommit umfasst Core, Prompt, Guard, Import, Legacy, Diagnoseerfassung und -export, Modellzugriff und native Extraktion, App, Manifest, Build, Version und CI. Lease, Cancellation und Ressourcenbereinigung wurden mit den erhaltenen Regressionstests erneut geprüft.

## Ausgeführte Prüfungen

Linux amd64, Eclipse Temurin JDK 17.0.17+10, Gradle 8.11.1 (Distributionsarchiv per SHA-256 geprüft), SDK-Plattform 35, Build-Tools 35.0.0. Diese drei Befehle wurden vor und nach der Änderung im separaten Worktree ausgeführt.

```sh
gradle -p sunny-core --no-parallel --max-workers=2 clean test
gradle -p sunny-standalone-poc --no-parallel --max-workers=2 clean testDebugUnitTest assembleDebug
gradle -p sunny-standalone-poc --no-parallel --max-workers=2 :sunny-runtime-android:testDebugUnitTest :sunny-runtime-android:testReleaseUnitTest
```

| JUnit-XML-Quelle | Klassen | Baseline | Fix |
| --- | ---: | ---: | ---: |
| `sunny-core/build/test-results/test` | 3 | 131 | 131 |
| `sunny-standalone-poc/build/test-results/testDebugUnitTest` | 8 | 59 | 59 |
| `sunny-runtime-android/build/test-results/testDebugUnitTest` | 2 | 21 | 29 |
| `sunny-runtime-android/build/test-results/testReleaseUnitTest` | 2 | 21 | 29 |
| **Gesamt** | | **232** | **248** |

In beiden Ständen waren `failures`, `errors` und `skipped` in jeder Suite **0**. Die XML-Testfälle wurden über `classname` und `name` je Suite abgeglichen. Sämtliche Basis-Methoden sind vorhanden und keine bestehende Testerwartung wurde geändert. Adapter Debug und Release melden dieselben acht zusätzlichen Methoden. Die Adapter-Debug-Suite lief jeweils als Teil des Standalone-Aufrufs und war beim anschließenden Adapter-Aufruf bereits aktuell.

| JUnit-Klasse | Neue Methode | Nachweis |
| --- | --- | --- |
| `LiteRtModelBackendTest` | `passesExactTokensThroughToCore` | Beide exakten Tokens bleiben identisch und liefern die zugehörigen Core-Antworten |
| `LiteRtModelBackendTest` | `removesExactlyOneTerminalLfBeforeCoreValidation` | Beide Tokens mit genau einem LF ergeben die zugehörigen Core-Antworten, bei vollständigem nativen Fake-Lebenszyklus |
| `LiteRtModelBackendTest` | `preservesOtherNativeOutputsForStrictCoreRejection` | CRLF, CR, zwei LF, führender LF, Leerzeichen, Tab, literales Backslash-n, Zusatztext, beide Tokens, Kleinschreibung, NBSP, Unicode-Zeilentrenner, NUL, leer und null bleiben als Backend-Wert erhalten und werden vom Core abgelehnt |
| `LiteRtModelBackendTest` | `passesTerminalLfThroughLegacyTestAndImportProbe` | Legacy und gemeinsamer Importprobe-Pfad reichen das LF durch |
| `NativeDiagnosticsTest` | `normalizesTerminalLfWithDiagnosticsWhileKeepingRawPreview` | Beide Tokens mit und ohne LF werden korrekt klassifiziert. Die Vorschau zeigt weiterhin die ursprüngliche escaped Ausgabe. Literales Backslash-n wird trotz gleicher Vorschau abgelehnt |
| `NativeDiagnosticsTest` | `rejectsMultipartToolAndChannelResponsesEvenWithMatchingPreview` | Multipart und das gemeinsame Strukturmerkmal für Tool- und Channel-Ausgaben liefern keine Klassifikation trotz passender Vorschau |
| `NativeDiagnosticsTest` | `cleanupFailurePreventsLfClassificationAndQuarantinesAccess` | Fehler beim Cleanup verhindert Annahme, lässt die lokale Vorschau bestehen und sperrt weitere Zugriffe |
| `NativeDiagnosticsTest` | `deadlinePreventsLfClassificationButKeepsPreviewAndCleansUp` | Abgelaufene Deadline verhindert Annahme, Cleanup läuft und der Zugriff wird wieder freigegeben |

Die Adapterklassen liegen im Paket `de.meinhelfer.sunny.runtime.android`. Der erhaltene Standalone-Test `BrainDiagnosticReportTest.recordsCoreVerdictWithoutChangingValidationOrReplayingInput` prüft die Ablehnung von `ACK` mit LF bei direkter Eingabe in den Core über ein Runtime-Fake. Der Berichtsexport wurde zusätzlich anhand des unveränderten Codes geprüft.

### APK, Medien und Scope

- Beide lokalen Debug-APKs mit `aapt dump badging`, `aapt dump permissions` und `aapt dump xmltree` geprüft. Paket `de.meinhelfer.sunny.devtools`, Version `5 / 0.4.1-devtools`, genau eine Activity (`de.meinhelfer.sunny.poc.MainActivity`), `allowBackup=false`, keine Berechtigungen, Services, Receiver, Provider, Queries, Activity-Aliase, HOME-Kategorie oder Shared UID.
- `apksigner verify --verbose --print-certs` und `zipalign -c -P 16 4` erfolgreich. Die verifizierte Signatur stammt aus dem regulären Debug-Build.
- 36 WebP-Dateien im Quellbaum und in beiden APKs geprüft (`sunny_su01.webp` bis `sunny_su35.webp` und `sunny_beta.webp`). RIFF/WEBP-Header, Größenfelder und identische Quellmedien-SHA-256 vor und nach der Änderung geprüft.
- SHA-256 des lokalen Baseline-Debug-APKs `de304072710a251e535429916f8ae03ddaebb2a4bc520d5ac6a9a073bf6258f3`.
- SHA-256 des lokalen Fix-Debug-APKs `d1c61d386458f529734f048a23d0e98844ab6c8a872bf489691ddfcbd2131bcc`.
- `git diff --check` und Abgleich der vier freigegebenen Pfade durchgeführt. Der Vergleich für `app`, `sunny-core` sowie die beiden Root-Gradle-Dateien gegen den Workflow-Pin `a29d32ff5d5ceee7d00e5d851b2e33a7ddcc30db` ist leer. Der Adapter-Pin `5f38e1ca2fa967ba169afa2bbd3647f33b5beb6d` entspricht dem Adapter der Baseline. Für den Fix wurde der Adapter gezielt gegen die Dateifreigabe geprüft.

## Grenzen und Rücknahme

Beide Standalone-Builds meldeten denselben Deprecation-Hinweis in `AndroidVoiceOutput.kt` und verpackten `liblitertlm_jni.so` ohne Symbol-Stripping. Die Android-Unit-Tests verwenden synthetische Fake-Antworten einschließlich der bestehenden Extraktionsschnittstelle. JNI-Inferenz, tatsächliche Modellantworten, Geräteinstallation und Offline-Geräteabnahme waren nicht Teil dieser Prüfung. Der bestehende Workflow startet für diesen Arbeitsbranch nicht automatisch und pinnt einen älteren Adapterstand. Die unabhängige CI für den exakten Draft-PR-Head einschließlich der neuen Tests wird separat durch die Projektzentrale 00/1 koordiniert.

Der [Draft-Pull-Request für den Arbeitsbranch](https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/pulls?q=is%3Apr+head%3Acodex%2Fsunny-brain-native-lf-fix+base%3Aentwicklung%2Fsunny-v04-brain) zielt auf `entwicklung/sunny-v04-brain`. Vor Integration genügt zur Rücknahme das Schließen des Drafts. Nach einer separat freigegebenen Integration lässt sich die Änderung durch Revert des integrierten Fix-Commits zurücknehmen. Die Änderung hat keine Datenmigration.
