# CODEX-MH-01 – Einnahmebestätigungen

**B01 · P0 · Quellprüfung und synthetischer Offline-Vergleich**
Prüfbasis `b41facbc068db4dd1e37a003cc7693a81afc77e3` auf `entwicklung/sunny-2`. Ausführungsfreigabe `52447c2a27e79c076b4e3fa9553418eb67b0e4c6` und Originalblock MH-01. Die Geräteabnahme bleibt offen.

Eine bereits angezeigte Meldung kann unter der Bedingung einer später zugestellten Bestätigungsaktion einen inzwischen dokumentierten Status überschreiben. Im Code ist die Änderung belegt. Sichtbarkeit der alten Meldung, tatsächliche Zustellung, Nutzerwirkung und Dubletten unter realer Nebenläufigkeit sind offen.

## Basis und Zuständigkeit

`git ls-remote --symref origin HEAD refs/heads/entwicklung/sunny-2 refs/heads/codex/mh-01-einnahmestatus-pruefung refs/heads/entwicklung/backup-security` ergab vor Branchanlage die angegebene Zielbasis; der Arbeitsbranch war remote frei. Remote-Standardbranch war `main` bei `637aecabcd1439f78a466619e3cbd42ffc688bfa`. Die Studienbasis `0f79d62b39bfa0b3c42c2d8b7780f998dddacb25` und Studienfreigabe `6ac7e971ad6c907557255ca46f576b64657e0bf7` sind historische Referenzen.

`git log --format='%h %s' --name-status 523aad3a..HEAD` ergab acht Commits (`3d22321`, `baefcfc`, `046893d`, `52447c2`, `9706bdd`, `7bcf0b9`, `d6f48d2`, `b41facb`). Zusammen ändern sie ausschließlich `docs/PROJECT_STATUS.md`, `docs/WORK-01-G-SECURITY-REVIEW.md` und `docs/WORK-01-G-STRATEGY-DECISIONS.md`. `git diff --exit-code 523aad3a HEAD -- . ':!docs'` war leer.

`AGENTS.md`, `docs/FILE_OWNERSHIP.md`, `docs/PROJECT_RULES.md`, `docs/PROJECT_STATUS.md`, `docs/SUNNY_ARCHITECTURE.md`, `docs/CODEX_WORKPACKAGES.md` und die WORK-02-Beschlüsse legen die Zuständigkeit fest. In den zum Prüfzeitpunkt offenen PRs #4, #5 und #18 gab es laut `gh pr list --state open --json number,headRefName,baseRefName,files` keine Überschneidung mit den beiden Ausgabepfaden. Die App-Lesepfade unter `reminder/`, `widget/` und die unten genannten ViewModel-, Dialog-, DAO- und Entitätsdateien sind beim Vergleich mit `entwicklung/backup-security` (`3518f249acfb8e156339fd72aa599a8415402a60`) identisch. Die Security-Zuständigkeit und die getrennten Ausgabepfade von MH-02 und MH-03 bleiben zugeordnet.

## Statische Belege

Alle Pfade der folgenden Tabelle liegen unter `app/src/main/java/de/meinhelfer/tag/` am oben angegebenen SHA.

| Pfad und Bedingung | Quellergebnis |
| --- | --- |
| `reminder/ReminderScheduler.kt`, `scheduleMedication`; `reminder/ReminderReceiver.kt`, `TYPE_MED` | **Belegt.** Der reguläre Alarm trägt die normalisierte Uhrzeit. Der Receiver prüft beim Erstellen der Meldung, ob Medikament und Uhrzeit noch existieren und ob die heutige Zeile bereits erledigt ist oder einen Status hat. In diesem Fall plant er neu und zeigt die Meldung nicht an. Die Direktaktion trägt Medikament-ID, Slot, beim Erstellen ermittelten Epoch-Tag und Benachrichtigungs-ID. Die Request-ID enthält Medikament und Slot, ohne Tag; `FLAG_UPDATE_CURRENT` erlaubt die Aktualisierung der Extras beim erneuten Erstellen. |
| `reminder/TakenReceiver.kt`, `onReceive` | **Belegt.** Nach `startupReady` und einfacher Extras-Prüfung sucht der Receiver mit `MED/refId/day/slot`. Fehlt die Zeile, fügt er eine normale erledigte Zeile ein. Findet er eine, setzt er `done=true`, `status=""`, `actual=""` und einen neuen `atMillis`-Wert. `note` und `amount` kommen aus der zuvor gelesenen Zeile. Das schützt diese Werte im seriellen Ablauf. Bei paralleler Änderung dazwischen kann der vollständige Zeilen-Update ältere Werte zurückschreiben. Eine erneute Prüfung des Plans, des aktiven Profils oder der Aktualität des Tags findet beim Antippen nicht statt. Anschließend wird die Meldung entfernt und das Widget aktualisiert. |
| `widget/HelperWidget.kt`, `takeButtons`; `summary/WidgetInfo.kt`, `nextIntake`; `widget/WidgetActionReceiver.kt`, `ACTION_YES` | **Belegt.** Der Widget-Einstieg verwendet aktuelle offene Medikament-IDs, heutigen Tag und das Zeitfenster. Die Rückfrage ist 30 Sekunden sichtbar. Die Auswertung von Ja lässt zusätzlich 60 Sekunden Spielraum und setzt anschließend den Rückfragewert zurück. Existierende Zeilen werden nur bei `!done && status.isEmpty()` geschrieben. Nein löscht den Rückfragewert und schreibt keine Checkins. Die Prüfung erfolgt je ID und gilt für die gerade gelesene Zeile. Sie macht Lesen und Schreiben nicht atomar. |
| `ui/CheckStatus.kt`; `ui/MainViewModel.kt`, `saveCheckin` und `resetCheckin`; `summary/SummaryBuilder.kt`, `normSlot` | **Belegt.** Die App kann `SKIPPED` und `LATE` samt tatsächlicher Uhrzeit erfassen. `saveCheckin` normalisiert Slotwerte wie `8:0` zu `08:00`, aktualisiert den Zeitstempel und erhält bei null übergebene Eigenschaften. `resetCheckin` löscht Status und tatsächliche Uhrzeit und setzt den Haken zurück. Notiz und Menge bleiben bei diesem Pfad erhalten. Ein historischer abweichender Rohslot kann durch `find` übersehen werden. Ob solche Zeilen im Feld existieren, ist **offen**. |
| `ui/IntakeDialog.kt`; `ReminderReceiver.TYPE_MED`; `HelperWidget.takeButtons` | **Belegt.** Bei `askAtIntake` zeigt die Meldung im regulären Erzeugungspfad keine Direktaktion. Der Widget-Knopf öffnet ebenfalls das Eingabefenster, sobald ein offenes Medikament im Slot die Abfrage benötigt. Der Dialog liest gespeicherte oder geplante Mengen, prüft Eingaben und übergibt bei Bestätigung Menge und optionale Notiz an `saveCheckin`. Eine nachträgliche Planänderung bei alter bereits ausgestellter Aktion ist am Gerät **offen**. |
| `data/Daos.kt`, `CheckinDao`; `data/Entities.kt`, `Checkin` und `Medication` | **Belegt.** `find` vergleicht die vier Werte exakt und liefert mit `LIMIT 1` nur eine Zeile. Die Entität verwendet eine automatisch erzeugte ID ohne eindeutigen Index für die vier Werte. Personenzuordnung entsteht über die Medikament-ID, deren Medikamentzeile `personId` enthält. Ein separates `personId`-Feld in `Checkin` fehlt. Zwei getrennte Find/Insert-Abläufe können bei geeigneter Reihenfolge beide „fehlt“ lesen. Ein tatsächliches Auftreten bleibt **offen**. |
| `reminder/Notifications.kt`, `show`; `MainActivity.kt`, Intent-Einstieg und App-Sperre | **Belegt.** `show` prüft ab Android 13 das Melderecht und verwendet standardmäßig den Kanal `erinnerungen`. Der Fensterweg kann Person und Zielansicht übergeben und läuft über die Activity. Die Direktbestätigung läuft im Receiver mit `startupReady`-Prüfung. Gerätewirkung der App-Sperre und der Kanaleinstellungen bleibt **offen**. |

## Fälle und Nachweisstatus

„Belegt“ und „widerlegt“ beziehen sich jeweils auf die benannte Evidenz und Sollannahme. Ein Vergleichsergebnis mit synthetischer Eingabe prüft die Auswertung. Die Geräte-Spalte bleibt mangels gesonderter Freigabe offen.

| Fall | Quellprüfung und Soll | Gerät |
| --- | --- | --- |
| Offener Slot, einmalige Bestätigung | **Belegt:** Beide Direktpfade können eine Zeile einfügen oder einen offenen Eintrag abschließen. Soll ist genau eine erledigte Zeile am Ziel. | Offen |
| Bereits erledigt und wiederholt angetippt | **Widerlegt für den Receiver:** Die Zeile bleibt beim seriellen erneuten Aufruf zwar einzeln, der Zeitstempel wird erneut gesetzt. **Belegt für den Widget-Zweig:** Eine bereits erledigte gefundene Zeile wird ausgelassen. | Offen |
| Alte Meldung nach „bewusst nicht gegeben“ | **Widerlegt für den Receiver:** Bei Zustellung verliert die gefundene Zeile `SKIPPED` und erhält einen Haken. Der Widget-Zweig lässt die Zeile wegen des Status aus. | Offen |
| Alte Meldung nach „später genommen“ | **Widerlegt für den Receiver:** Bei Zustellung gehen `LATE` und die tatsächliche Uhrzeit verloren. Notiz und Menge werden bei serieller Verarbeitung kopiert. Der Widget-Zweig lässt die Zeile aus. | Offen |
| Meldung vom Vortag | **Belegt:** Die Aktion verwendet den im Intent enthaltenen Tag ohne Heute-Prüfung. **Offen:** Welche Aktion nach neuer Meldung noch sichtbar ist und welche Extras ankommen. | Offen |
| Wechsel zur Person B mit gleichem Slot | **Belegt:** Direktpfade adressieren Medikament-IDs. Der Profilwechsel allein ändert einen bereits empfangenen Schlüssel nicht. Das erneute Rendern des Widgets kann die hinterlegten Extras aktualisieren. | Offen |
| Zwei Bestätigungen für denselben Anlass | **Offen:** Aus dem getrennten Lesen und Schreiben sowie dem fehlenden Unique-Index ergibt sich ein möglicher Doppelinsert. Ein sequenzieller zweiter Aufruf mit exakt demselben Schlüssel findet im Normalfall die erste Zeile. | Offen |
| Fehlendes Melderecht, Widget-Nein, Mengenabfrage | **Belegt:** Die Publikation der Meldung ist unter der beschriebenen Berechtigungsbedingung gesperrt. Nein hat keinen Checkin-Schreibpfad. Die reguläre Mengenabfrage führt ins Eingabefenster. | Offen |
| Sunny aus/ein ohne Modell | **Belegt:** Die untersuchten Speicherpfade verzweigen nicht anhand des Sunny-Schalters. Die synthetische positive Kontrolle erfüllt in beiden Zuständen dasselbe Soll. | Offen |

## Offline-Vergleich

`python3 tools/work02/test_mh01_einnahmeprotokoll.py --compare DATEI` liest ein lokales UTF-8-JSON im folgenden Format. Ausschließlich synthetische Daten verwenden. Pseudonyme A/B und positive synthetische Medikament-IDs beibehalten. `before` und `after` enthalten vollständige Checkin-Listen für denselben abgegrenzten Bestand, einschließlich der Kontrollen für beide Personen, benachbarte Tage und Slots, soweit der Fall diese prüft. Je Widget-Gruppenaktion entweder nur ein offenes Medikament verwenden oder mehrere Änderungen einzeln auf dafür abgegrenzten Beständen bewerten. `[]` bedeutet beobachteter leerer Bestand. Fehlende Aufzeichnung wird mit `observed: false` oder `null` für die fehlende Liste markiert. Für beide Sunny-Stellungen dieselben Fälle mit `model: false` getrennt erfassen.

```json
{
  "synthetic": true,
  "cases": [
    {
      "sunny": false,
      "model": false,
      "observed": true,
      "expect": "confirm",
      "target": {"person": "A", "medication": 11, "day": "2026-01-02", "slot": "08:00"},
      "before": [],
      "after": [
        {"person": "A", "medication": 11, "day": "2026-01-02", "slot": "08:00",
         "done": true, "status": "", "atMillis": 1767340800000,
         "actual": "", "note": "", "amount": null}
      ]
    }
  ]
}
```

`day` bezeichnet den geplanten lokalen Kalendertag (ISO-Datum), `slot` die geplante Uhrzeit (`HH:mm`), `actual` die dokumentierte Uhrzeit (leer oder `HH:mm`), `atMillis` den gespeicherten Zeitstempel in Epoch-Millisekunden und `amount` die gespeicherte Menge als Zahl oder explizites null. Ein unbekanntes Feld auslassen, statt es leer oder null zu schätzen. Das Format setzt kanonische Slotwerte voraus. Abweichende Rohschlüssel und fehlenden Zugriff auf Zeilen separat als offen protokollieren.

`confirm` bedeutet, dass ein fehlender oder offener Eintrag einmal normal abgeschlossen werden soll, während ein bereits erledigter oder explizit beantworteter Eintrag mit allen Feldern erhalten bleiben soll. Beim ersten Abschluss prüft das Programm einen positiven, gegenüber dem vorherigen Wert nicht rückwärts laufenden Zeitstempel und den Erhalt bereits erfasster Uhrzeit, Notiz und Menge. `preserve` verlangt unveränderten Zustand, etwa nach Widget-Nein. Änderungen an fremden Schlüsseln und Mehrfachzeilen am Ziel werden gemeldet. Das Programm bewertet nur die übergebenen Momentaufnahmen und prüft weder ihre Herkunft noch die tatsächliche Vollständigkeit der Fallmatrix. Exitcode 0 bedeutet passender erfasster Zustand mit beiden Sunny-Stellungen, 1 bedeutet mindestens eine Abweichung und 2 bedeutet ausschließlich fehlende oder unvollständige Evidenz. Das Beispiel allein liefert 2, da die zweite Sunny-Stellung fehlt.

## Geräteplan nach separatem GO

1. Isoliertes Debug-Testgerät und synthetische Profile A/B verwenden. Offline bleiben. Android-Version, Zeitzone, App-Sperre, Kanal `erinnerungen`, Melderecht, Sunny-Schalter und fehlendes Modell festhalten. Für A zwei unabhängige Ereignisse mit und ohne Mengenabfrage anlegen. B erhält einen Kontrollslot zur gleichen Zeit, aber mit eigener Medikament-ID.
2. Für den Standardslot Meldung sichtbar stehen lassen. In Heute einmal „bewusst nicht gegeben“ und in einem separaten Durchlauf „später genommen“ mit Testuhrzeit erfassen. Den vollständigen Vorherzustand festhalten. Wenn die alte Meldung noch sichtbar ist, die reguläre Direktaktion einmal antippen. Heute, Verlauf, Tagesplan und Widget nach Rückkehr abgleichen. Eine verschwundene oder gesperrte Aktion als offen mit Grund protokollieren.
3. Für Erstabschluss, Wiederholung bei bereits normal erledigter Zeile, alte Meldung vom Vortag, Wechsel zu B und zwei zeitnahe Bestätigungen mit regulären Bedienelementen getrennte Ausgangsbestände verwenden. Zeilenzahl und alle Felder erfassen. Wenn die zeitliche Überlappung oder der vollständige Datenbestand nicht beobachtbar ist, das betreffende Kriterium offen lassen.
4. Widget-Rückfrage mit Nein abbrechen und unveränderten Bestand prüfen. Melderecht im isolierten Testprofil entziehen und die reguläre Anzeige prüfen. Bei Mengenabfrage den Fensterweg für eine synthetische Menge, optionale Notiz und den Rückweg prüfen. App-Sperre und Kanal bei der Interpretation festhalten. Mit Sunny aus und ein ohne Modell wiederholen und fachliche Ergebnisse derselben Fälle abgleichen.
5. Einen reproduzierten Widerspruch mit SHA, Einstieg, beobachtetem Zustand und Wiederholbarkeit dokumentieren. Er sperrt die fachliche Freigabe des betroffenen Bedienwegs. Bis dahin bleibt die Geräteabnahme offen.

## Tests, Grenzen und Rücknahme

Lokal unter Python 3.12.14 ergab `python3 tools/work02/test_mh01_einnahmeprotokoll.py --self-test` **6 Tests**, null Fehler, Fehlschläge und Skips. Die Positivkontrollen decken beide Sunny-Stellungen, Abschluss und Wiederholung ab. Absichtlich verfälschte Person, Medikament-ID, Tag, Slot, Mehrfachzeile, Haken, Status, tatsächliche Uhrzeit, Zeitstempel, Notiz und Menge werden erkannt. Weitere Kontrollen prüfen Abbruch, fehlende Beobachtung, unvollständige Felder und die Dateiauswertung. Es gab keine Geräte-, Emulator- oder Produktpfadausführung für MH-01.

Der unabhängige [Runtime-Lauf 46275118222, Job 141384513960](https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/actions/runs/46275118222/job/141384513960) auf `523aad3a058c13908d96e97cd285b1f76270fe9b` protokolliert die JUnit-XML-Summen. Der Job und der separate [Core-Lauf 46275118170](https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/actions/runs/46275118170) sind erfolgreich. Die Ergebnisse gelten für den identischen ausführbaren App-Baum der Prüfbasis. Die zwei neuen Prüfdateien lösen nach den Pfadfiltern keine Core-/Runtime-PR-CI aus.

| Suite / XML-Verzeichnis unter `build/test-results` des Moduls | Ausführungen | Failures | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: |
| sunny-core / test | 208 | 0 | 0 | 0 |
| sunny-runtime-android / testDebugUnitTest | 14 | 0 | 0 | 0 |
| sunny-runtime-android / testReleaseUnitTest | 14 | 0 | 0 | 0 |
| app / testDebugUnitTest | 93 | 0 | 0 | 0 |
| Gesamt | 329 | 0 | 0 | 0 |

Die CI verwendete Ubuntu, JDK 17, Gradle 8.11.1, SDK 35 und Build Tools 35.0.0. Dort liefen die folgenden Befehle und die APK-Identitäts-/Lab-Isolationsgates erfolgreich. Android-Gradle-Läufe wurden für diesen Draft lokal nicht wiederholt. Die Ursache des früheren intermittierenden KSP-Fehlers bleibt gemäß Projektstatus offen. Unabhängiges Review des Prüfskripts und der Quellenbefunde durch 00/1 steht aus.

```sh
gradle -p sunny-core --no-daemon --max-workers=4 clean test
gradle --no-daemon --max-workers=4 :sunny-runtime-android:testDebugUnitTest :sunny-runtime-android:testReleaseUnitTest :app:testDebugUnitTest :app:assembleDebug :app:assembleLab
```

Falls die Geräteprüfung den Widerspruch reproduziert, ist die kleinste separat freizugebende Korrekturoption ein gemeinsamer atomarer Direktabschluss mit normalisiertem Schlüssel für Widget und Meldung. Innerhalb einer Transaktion den aktuellen Zustand prüfen, nur offene Zeilen abschließen und bei Wiederholung Zeitstempel und übrige Felder erhalten. Fehlende Zeilen nur unter derselben Schutzbedingung einfügen. Für Altbestände zuerst Mehrfachzeilen und abweichende Slotformate lesend erfassen. Mehrdeutige bestehende Zeilen müssten unverändert bleiben und separat bewertet werden. Eine spätere Unique-Regel mit Datenmigration wäre ein eigener Auftrag. Der gewohnte einzelne Bestätigungsschritt kann so erhalten bleiben. Ob zusätzliche Aktualitätsprüfungen nötig sind, hängt von den Beobachtungen zu Vortag und Planänderung ab.

Der Draft enthält ausschließlich `docs/work-02/CODEX-MH-01-REPORT.md` und `tools/work02/test_mh01_einnahmeprotokoll.py`. Rücknahme vor Integration durch Schließen des Drafts, nach einer gegebenenfalls separat genehmigten Integration durch Revert des isolierten Prüfcommits.
