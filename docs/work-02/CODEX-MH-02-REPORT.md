# CODEX-MH-02 – Zielperson und Schreibabschluss beim Health-Connect-Import

**B02, P0.** Der Quellcode bindet die angezeigte Zielperson bei Bestätigung nicht an den Schreibauftrag. Der manuelle Einstieg meldet die ausgewählte Anzahl schon nach Anstoß des asynchronen Speicherns. Tatsächliche Fehlzuordnung, Teilimport und Dubletten bleiben ohne Gerätebeobachtung offen.

## Prüfbasis und Dateizuständigkeit

Ziel `entwicklung/sunny-2` bei `b41facbc068db4dd1e37a003cc7693a81afc77e3`, Arbeitsbranch `codex/mh-02-health-import-pruefung`. Grundlage sind der Originalblock MH-02, die WORK-02-Beschlüsse und die Ausführungsfreigabe `52447c2a27e79c076b4e3fa9553418eb67b0e4c6`. Die historische Studienbasis ist `0f79d62b39bfa0b3c42c2d8b7780f998dddacb25`, Studienfreigabe `6ac7e971ad6c907557255ca46f576b64657e0bf7`.

Vor der Branchanlage wurden `AGENTS.md`, `docs/FILE_OWNERSHIP.md` und die in AGENTS.md genannten Projektunterlagen abgeglichen. `git ls-remote --symref origin HEAD refs/heads/entwicklung/sunny-2 refs/heads/codex/mh-02-health-import-pruefung` zeigte die obige Zielbasis und einen freien Arbeitsbranch. Der Standardbranch `main` stand bei `637aecabcd1439f78a466619e3cbd42ffc688bfa`. `git log --oneline --name-status 523aad3a..FETCH_HEAD` zeigte acht Commits (`3d22321`, `baefcfc`, `046893d`, `52447c2`, `9706bdd`, `7bcf0b9`, `d6f48d2`, `b41facb`). Sie betreffen ausschließlich `docs/PROJECT_STATUS.md`, `docs/WORK-01-G-SECURITY-REVIEW.md` und `docs/WORK-01-G-STRATEGY-DECISIONS.md`. `git diff --exit-code 523aad3a FETCH_HEAD -- . ':!docs'` bestätigte den identischen ausführbaren Baum. Die offenen PRs #4, #5, #18 und #22 überschneiden sich laut `gh pr list --state open --json number,headRefName,baseRefName,files` nicht mit den Schreibpfaden von MH-02. Der vorhandene MH-01-Draft liegt auf einem eigenen Branch.

## Lesender Quellbefund

Die Pfade beziehen sich auf `app/src/main/java/de/meinhelfer/tag/` am Basis-SHA.

| Pfad | Befund |
| --- | --- |
| `ui/VitalScreen.kt`, `ui/HealthImport.kt:73–179` | **Belegt.** „Trinken und Werte“ lädt für das gewählte Zeitfenster im Coroutine-Scope. Die Vorschau verwendet `HealthValues.newOnes(list, vitals)` gegen die beim Abruf übergebene sichtbare Liste. `found` ist ohne Personenschlüssel gespeichert. Der Dialog erhält die aktuelle Person aus der Komposition, bei fehlender Person die ID 1 für die Quelleneinstellung. Bestätigen startet `vm.importVitals(chosen, labels)`, setzt sofort „N Wert(e) übernommen“ und schließt die Vorschau. |
| `ui/VitalScreen.kt`, `ui/HealthImport.kt:186–227` | **Belegt.** Der Heute-Hinweis lädt die letzten drei Tage bei vorhandenen gespeicherten Quellen, verfügbarer Schnittstelle und Leserecht. Er filtert nach Paketquellen und Zeilen der Person, `fresh` ist nach Personen-ID gespeichert. Der Modalzustand `show` verwendet kein Personenargument als Schlüssel. Die Bestätigung startet dieselbe Schreibroutine und räumt Hinweis und Dialog sofort auf. Eine numerische Übernahmemeldung wie im manuellen Einstieg fehlt. |
| `ui/HealthImport.kt:246–329`, `health/HealthConnectReader.kt:61–140` | **Belegt.** Der Leser ermittelt Rechte, liest freigegebene Arten in Seiten und erstellt plausible Kandidaten mit Zeit, Art, Werten, Einheit und dem Paketnamen als Herkunft. Die Vorschau gruppiert nach Paket-ID. Gleiche Anzeigenamen können unterschiedliche Paketquellen verdecken. Eigene Quellen werden ausgeblendet. Der Dialog zeigt den Personennamen und speichert die Quellenauswahl unter der Dialog-ID, übergibt beim Bestätigen aber nur Kandidaten und Labels. Abbrechen startet keinen Import. Die ausdrückliche Markierung „eigenes Gerät“ speichert eine Quelleneinstellung bereits im Dialog. |
| `summary/HealthValues.kt`, `newOnes`; `ui/MainViewModel.kt:142–144` | **Belegt.** Die sichtbare Liste folgt der aktiven Person. Die Vorschau unterdrückt bereits sichtbare Werte anhand Art, Zeitabstand bis zwei Minuten und Werttoleranz, anschließend nach Art, Minutenbucket und erstem Wert. Die Entscheidung nutzt weder Paket-ID noch eine stabile externe Datensatz-ID. Je nach Bestand können inhaltlich ähnliche Werte verschiedener Quellen zusammenfallen. Die Vorschauprüfung schützt nicht vor einem Retry mit altem oder noch nicht aktualisiertem Zustand beim Schreiben. |
| `ui/MainViewModel.kt:215–228`, `data/Logs.kt:14–30,55–68`; `data/Daos.kt` | **Belegt.** `importVitals` startet im `viewModelScope`, bestimmt den Tag in der Systemzeitzone und liest `_personId.value` für jede Zeile vor einem suspendierenden `insert`. `VitalDao` liegt in `Logs.kt`, nicht in `Daos.kt`. Die Tabelle verwendet eine generierte Zeilen-ID und der Import speichert die Herkunft als Anzeigenamen in der Notiz. Die Schreibschleife prüft keine Dublette und hat keine gemeinsame Transaktion, keinen Ergebnis-Callback an den Aufrufer und keine eigene Behandlung eines Teilausfalls. Eine Ausnahme oder Unterbrechung kann bereits eingefügte Zeilen zurücklassen. Eine unveränderte aktive ID hält alle Zeilen beim gleichen Profil, sofern sie der Vorschau entspricht. |
| `MainActivity.kt:76,145,195–201`; `ui/MainViewModel.kt:1132–1137` | **Belegt.** Start und neuer Intent können eine Personenwahl anstoßen. Der Existenzcheck und `selectPerson` aktualisieren die aktive ID. Der Modal-Dialog erschwert den normalen manuellen Wechsel während der Vorschau. Ob ein Intent oder direkter Wechsel das Speicherfenster tatsächlich trifft, bleibt **offen**. |
| `ui/MainViewModel.kt:174–197` | **Belegt.** Der Dokument-/OCR-Import erhält eine explizite Personen-ID, prüft gegen seinen geladenen Bestand mit eigener Duplikatregel und ruft nach der Schleife `onDone(added, skipped)` auf. Das ist ein Vergleich für den Aufrufvertrag. |
| `app/src/test/java/de/meinhelfer/tag/summary/HealthValuesTest.kt` und `VitalImportTest.kt` | **Belegt.** Die Tests decken Dublettenheuristik, Plausibilität und Quellenlabels beziehungsweise OCR-Parsing ab. Sie führen keinen Health-Connect-Import mit einem Personenwechsel oder einem fehlgeschlagenen Insert aus. |

**Offene Gerätefälle:** A→B vor der ersten Zeile, A→B zwischen Zeilen, Abbruch während der Speicherung, Fehler bei der zweiten Zeile, Retry vor oder nach Aktualisierung der Liste, Rechteentzug zwischen Vorschau und Bestätigung sowie Sichtbarkeit des Abschlusses. Statisch ist eine zu frühe Meldung im manuellen Call-Site belegt, weil die Anzeige keinen Schreibabschluss abwartet. Die tatsächliche zeitliche Reihenfolge einzelner UI-Frames und Inserts bleibt offen.

## Offline-Prüfer

`python3 tools/work02/test_mh02_importzuordnung.py --compare DATEI` liest lokale UTF-8-JSON-Dateien. Die Beobachtung beginnt bei der Bestätigung oder beim Abbruch. Pro Kandidat vorab eine unterscheidbare synthetische Kennung vergeben und im isolierten Bestand Zuordnung über Art, Messzeit, Wert(e), Einheit und sichtbare Herkunft festhalten. Gleiche Zeit und Quelle bei A und B sind erwünscht. Unterscheidbare Testwerte erlauben, eine Zeile auch bei falscher Person dem ursprünglichen Kandidaten zuzuordnen. Bei nicht eindeutig identifizierbaren Zeilen bleibt der Fall offen. IDs sind reine Beobachtungsschlüssel, keine zusätzlichen App-Felder.

```json
{
  "synthetic": true,
  "cases": [{
    "target": "A",
    "action": "confirm",
    "candidates": ["a1", "a2", "b1"],
    "selected": ["a1", "a2"],
    "before": [{"candidate": "b1", "person": "B"}],
    "after": [{"candidate": "b1", "person": "B"},
              {"candidate": "a1", "person": "A"},
              {"candidate": "a2", "person": "A"}],
    "observed": true,
    "final": true,
    "reported": 2,
    "report_timing": "after_commit"
  }]
}
```

`target` ist die in der Vorschau bestätigte Person. `selected` nennt die Sollauswahl, beim Retry einschließlich der beabsichtigten, gegebenenfalls schon vorhandenen Zeilen. `before` und `after` enthalten im abgegrenzten Kandidatenbestand alle beobachteten Zeilen von A und B, je Zeile ein Listenelement. `[]` steht für einen nachweislich leeren Bestand. Bei fehlender Liste, unbeobachteter Aktion oder fehlendem Nachweis des abschließenden Bestands `null` beziehungsweise `false` verwenden. „Abschließender Bestand“ bezieht sich auf den beobachteten Versuch einschließlich seines Endes bei Abbruch oder Fehler. Eine beliebige Wartezeit allein belegt keinen Abschluss.

`reported` ist die beobachtete Übernahmezahl, `"none"` bei beobachtetem Ausbleiben einer Erfolgsmeldung oder `null` bei fehlender Beobachtung. Für eine Zahl markiert `report_timing` die belegte Reihenfolge mit `before_commit` oder `after_commit`, sonst `null`. `"none"` wird mit `"none"` kombiniert. Gerade beim Heute-Einstieg kann eine Meldung regulär ausbleiben. Die UI-Meldung allein belegt keinen Datenbankabschluss.

`confirm` und `retry` erwarten genau eine Zeile je ausgewähltem Kandidaten bei der Zielperson und unveränderte Kontrollzeilen. Eine schon einmal vorhandene und unveränderte Zielzeile zählt als übersprungen. `abort` erwartet unveränderte Bestände. Der Prüfer zeigt die Soll- und Ist-Häufigkeiten für A und B je Kandidat sowie die Zahl korrekt übernommener, übersprungener, unveränderter und abweichender Kandidaten und weist unbekannte Evidenz aus. Exitcode 0 bedeutet passendes Soll für die eingegebenen Fälle, 1 mindestens eine Abweichung, 2 ausschließlich offene oder ungültige Beobachtungen. Der Prüfer bezieht seine Aussage aus den Momentaufnahmen und der erfassten Zeitfolge. Er belegt weder deren Vollständigkeit noch, dass die Eingabe am Gerät erzeugt wurde.

## Geräteprüfung nach gesonderter Freigabe

1. Isoliertes Debug-Gerät und lokale synthetische Quelle mit A/B verwenden. Quellenpaket und Anzeigename, Zeitzone, App-Version und Berechtigungszustand dokumentieren. Sunny aus, kein Modell, Flugmodus. Bei A „Trinken und Werte“ öffnen, Vorschau samt Zielperson und Quelle prüfen, abbrechen und beide Verläufe kontrollieren.
2. Zwei unterscheidbare Werte erneut auswählen, bestätigen und unmittelbar zum anderen Profil wechseln. Beide Verläufe, Mengenanzeigen, Meldung und Zeitpunkt der beobachteten Änderung erfassen. Vor und nach dem Versuch vollständige Schnappschüsse anlegen. Einstieg aus Heute wiederholen.
3. Gleiche Anzeigenamen bei unterschiedlichen Quellenpaketen sowie eine als eigenes Gerät ausgeschlossene Quelle prüfen. Rechteentzug vor Bestätigung, Unterbrechung danach und erneuten Versuch nach Rückkehr getrennt beobachten. Den Vorauswahlzustand und den schon vorhandenen Bestand beim Retry vermerken.
4. Wechsel vor erster Zeile oder zwischen Zeilen sowie Fehler bei der zweiten Zeile nur bewerten, wenn der Ablauf mit regulärer Bedienung und freigegebenem Testbestand beobachtbar ist. Andernfalls offen protokollieren. Ein bestätigter geteilter oder falsch zugeordneter Import sperrt die fachliche Abnahme dieses Ablaufs.

## Auswertung, CI und Rücknahme

`python3 tools/work02/test_mh02_importzuordnung.py --self-test` unter Python 3.12.14 ergab **6/6** ohne Fehler, Fehlschläge oder Skips. Darin enthalten sind vollständiger Import, Wechsel vor erster und zwischen zwei Zeilen, Teilerfolg mit verfrühter Vollmeldung, vollständiger Bestand trotz verfrühter Meldung, Retry mit und ohne Dublette, Abbruch, fehlende Beobachtung und Exitcodes der Dateiauswertung. Die Kontrollen sind synthetisch. Gerätebeobachtungen und angebundene Produktpfadausführungen wurden für MH-02 nicht erhoben.

Die [unabhängige Runtime-CI auf 523aad3a](https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/actions/runs/46275118222/job/141384513960) protokolliert die folgenden JUnit-XML-Ergebnisse. Der ausführbare Prüfbasisbaum ist identisch. Die beiden Prüfdateien fallen außerhalb der Core-/Runtime-PR-Pfadfilter. Android-Gradle-Läufe wurden lokal nicht wiederholt. Unabhängige Prüfung von Draft und Auswerter steht bei 00/1 aus. Die frühere intermittierende KSP-Ursache bleibt laut Projektstatus offen.

| XML unter `build/test-results` des jeweiligen Moduls | Ausführungen | Fehler | Fehlschläge | Skips |
| --- | ---: | ---: | ---: | ---: |
| sunny-core / test | 208 | 0 | 0 | 0 |
| sunny-runtime-android / testDebugUnitTest | 14 | 0 | 0 | 0 |
| sunny-runtime-android / testReleaseUnitTest | 14 | 0 | 0 | 0 |
| app / testDebugUnitTest | 93 | 0 | 0 | 0 |
| Gesamt | 329 | 0 | 0 | 0 |

Die CI lief auf Ubuntu mit JDK 17, Gradle 8.11.1, Android SDK 35 und Build Tools 35.0.0. Die APK-Identitäts- und Lab-Isolationsgates waren erfolgreich. CI-Befehle:

```sh
gradle -p sunny-core --no-daemon --max-workers=4 clean test
gradle --no-daemon --max-workers=4 :sunny-runtime-android:testDebugUnitTest :sunny-runtime-android:testReleaseUnitTest :app:testDebugUnitTest :app:assembleDebug :app:assembleLab
```

Falls sich der Befund reproduzieren lässt, wäre eine separat freizugebende Minimaloption, die bestätigte Ziel-ID explizit zu übergeben und Prüfung auf bereits vorhandene Zeilen und Einfügen als atomaren Vorgang zu behandeln. Die UI ließe sich dann mit dem bestätigten Ergebnis statt der gewählten Anzahl aktualisieren. Bei gleicher Quelle und Zeit muss die erneute Übernahme am Ziel geprüft werden, ohne legitime andere Messungen oder Bestandszeilen anzutasten. Die Gegenoption wäre, den bestehenden Schutz beizubehalten, falls die beobachteten Einstiege Wechsel zuverlässig ausschließen und Retry sowie Abschluss funktionieren. Die derzeitige Evidenz belegt diese Voraussetzungen nicht.

Der Draft enthält ausschließlich `docs/work-02/CODEX-MH-02-REPORT.md` und `tools/work02/test_mh02_importzuordnung.py`. Rücknahme per Schließen des Drafts oder nach separat freigegebener Integration per Revert des isolierten Prüfcommits.
