# CODEX-6B.5 – Native semantische Klassifikationsmatrix

- Basis und PR-Ziel `entwicklung/sunny-v04-brain` bei `b1a85ed959938f996d95c68405f74ee49a00298f` (Sunny Brain `0.4.2-devtools`). Arbeitsbranch `codex/sunny-brain-semantic-matrix`.
- Getesteter Quellcommit `5916c35565b683b8a40af7e35eaf93fbe6bfc0a5`. Dieser Bericht folgt als reiner Dokumentationscommit.
- Auftrag `56fe12df744e582edfadb35cd209b7a81aaecb01`, Blob `dc63c704c8fa728c0c65f69a59b1968c244f4784`. Ausführungs-GO `b83c5b82e32ce8a54cf5c5bca5a02e6772a8071b`. Die Unterlagen wurden aus `entwicklung/sunny-2` gelesen. Der Entwicklungsbranch wurde direkt von der freigegebenen Basis abgezweigt. [Auftrag](https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/56fe12df744e582edfadb35cd209b7a81aaecb01/docs/CODEX-6B5-SEMANTIC-MATRIX.md) · [GO](https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/commit/b83c5b82e32ce8a54cf5c5bca5a02e6772a8071b)

## Implementierung

„Klassifikationsmatrix testen“ startet die festgeschriebenen sechs ACK- und sechs CLARIFY-Fälle in der Reihenfolge A01, C01 bis A06, C06. Jeder Fall erhält eine eigene Diagnose, eine frische `ManagedLocalRuntime` und eine eigene native Engine sowie Sitzung über `LiteRtModelBackend`. An den Adapter geht je Fall ausschließlich der synthetische Anfragetext. Der Modellprompt, die Normalisierung, das gemeinsame Modell-Lease, das kooperative Zeitlimit und die Quarantäne stammen unverändert aus dem freigegebenen Stand. „Native lokale KI testen“ nutzt weiterhin die bisherige Anfrage, die bisherigen Meldungen und den eigenen Diagnosebericht.

Der Matrixbericht enthält je Fall die Sollklasse, gegebenenfalls die vom Core akzeptierte Istklasse, Status, verfügbare feste Fehlercodes, Route und Fallback sowie die beobachteten Phasen- und Gesamtdauern. Er zählt formale Gültigkeit separat und zeigt eine Soll/Ist-Matrix der technisch abgeschlossenen Fälle. Ein gültiges falsches Label ist ein semantischer Fehlschlag. In diesem Fall läuft die Matrix weiter, damit die übrigen Fälle messbar sind. Bei technischem Fehler, nicht bestätigter Bereinigung, beobachteter Quarantäne oder Abbruch werden verbleibende Fälle als „Nicht ausgeführt“ ausgewiesen. Jeder gestartete Fall wird einmal versucht. Fehlende Diagnosezeiten und eine fehlende Quarantänebeobachtung erscheinen als „Unbekannt“. Für einen weiteren Lauf nach einer akzeptierten Klassifikation muss der Trace die native Bereinigung als abgeschlossen ausweisen.

Der Abbruch wartet auf die strukturierte Rückkehr aus dem nativen Aufruf. Bis dahin bleiben die Bedienaktionen des Brain-Panels auch bei Activity-Neuerstellung gesperrt. Die bestehende native Quarantäne schützt den Modellzugriff bei unsicherer Bereinigung weiterhin pro Prozess. Ein Matrixbericht bleibt im Speicher des aktiven Panels und kann ausdrücklich in die Zwischenablage kopiert werden. Er enthält weder Anfragetexte noch Rohantworten oder Ausnahmemeldungen. Die Matrix löst weder externe Dienste noch Aktionen aus.

## Automatisierte Prüfung

Temurin JDK 17.0.17, Gradle 8.11.1, Android SDK 35 und Build-Tools 35.0.0. Ausgewertet wurden die erzeugten `TEST-*.xml` unter den angegebenen `build/test-results`-Verzeichnissen. Die Kombinationen aus JUnit-Klasse und Testname wurden je Suite mit der lokal ausgeführten Basis verglichen.

| JUnit-Verzeichnis | Basis | Neu | Bestanden | Fehler | Fehlschläge | Übersprungen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `sunny-core/build/test-results/test` | 131 | 0 | 131 | 0 | 0 | 0 |
| `sunny-standalone-poc/build/test-results/testDebugUnitTest` | 59 | 18 | 77 | 0 | 0 | 0 |
| `sunny-runtime-android/build/test-results/testDebugUnitTest` | 29 | 0 | 29 | 0 | 0 | 0 |
| `sunny-runtime-android/build/test-results/testReleaseUnitTest` | 29 | 0 | 29 | 0 | 0 | 0 |
| **Gesamt** | **248** | **18** | **266** | **0** | **0** | **0** |

Alle 18 zusätzlichen Testnamen stammen aus `SemanticClassificationMatrixTest`. Die Tests verwenden die Matrixlogik und den Core-Klassifikationspfad mit synthetischer Fake Runtime. Sie prüfen die zwölf IDs, Reihenfolge und wortgetreue Runtime-Eingabe, beide korrekten Labels, gültige falsche Labels, ungültige und Null-Antworten, Modellfehler, Route und Fallback, Unterbrechung, Abbruch mit verzögerter Bereinigung, Ausführung ohne Überlappung, Stopp und Ausweisung der Restfälle, unbekannte Phasenzeiten, den Export und den alten Testpfad.

Ausgeführte Gradle-Befehle auf dem Arbeitsstand, in dieser Reihenfolge

```sh
gradle -p sunny-core --no-parallel --max-workers=2 clean test
gradle -p sunny-standalone-poc --no-parallel --max-workers=2 -I /tmp/sunny-6b5-unsigned.gradle clean testDebugUnitTest assembleDebug
gradle -p sunny-standalone-poc --no-parallel --max-workers=2 -I /tmp/sunny-6b5-unsigned.gradle :sunny-runtime-android:testDebugUnitTest :sunny-runtime-android:testReleaseUnitTest
gradle -p sunny-standalone-poc --no-parallel --max-workers=2 -I /tmp/sunny-6b5-unsigned.gradle testDebugUnitTest assembleDebug
```

Für die Basis wurde der Core-Befehl vor den Quelländerungen ausgeführt. Der separate Baseline-Checkout nutzte den zweiten Befehl mit zusätzlichem Task `:sunny-runtime-android:testReleaseUnitTest`. `testDebugUnitTest` führte dort auch die Debug-Tests des Adapters aus. Die lokale Gradle-Initialisierung außerhalb des Repositorys setzte ausschließlich `debug.signingConfig = null`, damit die APK für die Prüfung unsigniert blieb.

## APK und Isolation

- `aapt dump badging`, `aapt dump permissions` und `aapt dump xmltree` bestätigten Paket `de.meinhelfer.sunny.devtools`, Version `6` / `0.4.2-devtools`, genau eine Activity (`de.meinhelfer.sunny.poc.MainActivity`), deaktiviertes Backup und null Berechtigungen. Keine Services, Receiver, Provider, Queries, Activity-Aliasse, kein `sharedUserId` und kein HOME-Eintrag. Manifest- und Berechtigungsausgabe waren mit der lokalen Basis identisch.
- Alle 36 WebP-Ressourcen bestanden die RIFF-/WebP-Header- und Längenprüfung und waren im APK mit den Originaldateien sowie der Baseline-APK bytegleich. `zipalign -c -P 16 4` war erfolgreich.
- SHA-256 der lokalen Prüf-APK `6d99613637596f932e374a385af1149397fd07b78e1c4232f892f751755f216a`. `apksigner verify` meldete den erwarteten fehlenden Signaturnachweis. Die Debug-Zertifikatsprüfung erfordert eine signierte APK und lag außerhalb dieses Laufs. Die APK wurde lokal geprüft.
- `git diff --check` sowie die unveränderten Brain-Isolationsvergleiche gegen `a29d32ff5d5ceee7d00e5d851b2e33a7ddcc30db` für App, Core und Root-Builddateien sowie gegen `4b934a8a9bbb87deb1a6d2489b6bb9c2a3ed5440` für den Runtime-Adapter bestanden.

## Änderungsumfang und Rücknahme

| Datei | Änderung |
| --- | --- |
| `sunny-standalone-poc/src/main/kotlin/de/meinhelfer/sunny/poc/brain/NativeBrainCheck.kt` | Typisierte Klassifikation über denselben Core-Pfad und bisheriges Ergebnisformat für den alten Testbutton |
| `sunny-standalone-poc/src/main/kotlin/de/meinhelfer/sunny/poc/brain/BrainPanel.kt` | Matrixbutton, Fortschritt, Bericht, Abbruch und Sperre bis zur Rückkehr |
| `sunny-standalone-poc/src/main/kotlin/de/meinhelfer/sunny/poc/brain/SemanticClassificationMatrix.kt` | Feste Fälle, serielle Ausführung, Ergebnistypen und Export |
| `sunny-standalone-poc/src/test/kotlin/de/meinhelfer/sunny/poc/brain/SemanticClassificationMatrixTest.kt` | 18 automatisierte Tests |
| `docs/CODEX-6B5-REPORT.md` | Nachweise und Grenzen |

Zur Rücknahme vor einer Integration den Draft schließen. Nach einer separat freigegebenen Integration den Implementierungscommit und diesen Dokumentationscommit per Revert zurücknehmen. Es gibt keine Migration und keine zu löschenden Modell- oder Anwendungsdaten.

## Offene Nachweise für die Projektzentrale

- Der Arbeitsbranch fällt außerhalb der Push-Branchliste von `sunny-standalone-poc-tests.yml`. Beide exakten Zählgates am Brain-Ziel, Standalone-CI und geschützter Signing-Workflow, erwarten derzeit 59 Standalone-Tests und damit 248 gesamt. Für diesen Stand sind 77 beziehungsweise 266 zu koordinieren. Die übrigen Zähler und Null-Gates bleiben wie dokumentiert. Workflow- und Prüfstandsänderungen erfolgen in einem separaten Auftrag. [Standalone-CI](https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/b1a85ed959938f996d95c68405f74ee49a00298f/.github/workflows/sunny-standalone-poc-tests.yml) · [Signing-Workflow](https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/b1a85ed959938f996d95c68405f74ee49a00298f/.github/workflows/sunny-devtools-signing.yml)
- Die 266 bestandenen JVM-Tests ersetzen keine native Geräteprüfung. Der frühere Stand hatte laut Freigabe 8/8 Geräteprüfungen und 3/3 native Wiederholungen. Modellklassifikationsqualität, native Abbruchdauer und Android-UI-Interaktion sind für die Matrix noch unbeobachtet. Blockierende native Arbeit beendet sich an den bestehenden sicheren Rückkehrpunkten. Eine sofortige Unterbrechung ist damit nicht belegt.
- Die Geräteabnahme erfordert separates GO. Der Auftrag sieht zwei vollständige Offline-Durchgänge mit je zwölf Fällen in fester Reihenfolge vor. Ziel sind 24/24 technisch und semantisch korrekte Resultate ohne Fallback, mit getrennten Zählungen je Klasse und belegten Phasenzeiten. [Geräteplan im Auftrag](https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/56fe12df744e582edfadb35cd209b7a81aaecb01/docs/CODEX-6B5-SEMANTIC-MATRIX.md#spätere-geräteabnahme)
