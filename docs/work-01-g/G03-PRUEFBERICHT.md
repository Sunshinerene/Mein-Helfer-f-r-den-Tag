# CODEX-G03 · Dokumentcommit und Profilwechsel

**30.11.2026 · P0 · Quellprüfung**

Der Dokumentimport legt die verschlüsselte Datei ab und verwirft anschließend die Entwurfsdateien. Erst danach setzt `MainViewModel.addDocumentNow` die Personen-ID aus dem zu diesem Zeitpunkt aktiven Profil und ruft den DAO auf. Falls das Profil inzwischen gewechselt hat, kann der Eintrag beim neuen Profil landen. Scheitert der Versuch nach der Dateiablage und vor einem wirksamen Insert, kann die Datei ohne Referenz im dauerhaften Speicher bleiben. Der Catch zeigt eine Fehlermeldung und enthält keine Kompensation. Das sind Befunde am Quellcode. Ob und unter welchen UI- oder Lifecycle-Bedingungen sie tatsächlich eintreten, bleibt offen. [Dateiablage][commit] · [Speicheraktion][save] · [DAO-Aufruf][vm-insert]

## Basis und Zuständigkeiten

| Bezug | Stand |
| --- | --- |
| Studienbasis | `52447c2a27e79c076b4e3fa9553418eb67b0e4c6` |
| Ausführbare Referenz laut Projektstatus | `523aad3a058c13908d96e97cd285b1f76270fe9b` |
| Ausführungsfreigabe | `56fe12df744e582edfadb35cd209b7a81aaecb01` |
| Remote-HEAD von `entwicklung/sunny-2` zu Beginn | `b83c5b82e32ce8a54cf5c5bca5a02e6772a8071b` |
| Basis-SHA der geprüften Quellen und des Drafts | `5afe03ce354b38dd9a3c5aba3cd043a7391a3585` |
| Ergebnis-SHA der ausgeführten Vertragsprüfungen | `1c5abdcc37b16fd6170cb35b6566f8f38e06c941` |
| Arbeitsbranch und PR-Ziel | `codex/work01g-g03-pruefung` → `entwicklung/sunny-2` |

Der Zielbranch rückte während der Prüfung um `caab008` und `5afe03c` vor. Die beiden Commits ergänzten Projektstatus und MH-Testumgebung. Die finalen 13 Commits seit der Studienbasis ändern netto 12 Pfade unter `docs/`. Gegen Studienbasis und ausführbare Referenz war der Diff außerhalb von `docs/` leer. Der Ergebnis-SHA verankert das getestete Skript und die geprüften Quellen. Der folgende Commit enthält diesen Bericht. Sein SHA ist über `git log -1 --format=%H -- docs/work-01-g/G03-PRUEFBERICHT.md` auf dem Arbeitsbranch bestimmbar. [Vergleich mit der Studienbasis][compare] · [Ausführungsfreigabe][go]

Die offenen PRs zum Abgleich waren #4 und #5 gegen `main` sowie #18 (Launcher), #22 (MH-01) und #23 (MH-02) gegen den Zielbranch. #4 hat den Zielbranch selbst als Head. #23 liefert eine Quellprüfung zum Health-Connect-Import und schreibt nur eigene Prüfpfade. Für G03 waren kein eigener offener PR und kein Remote-Arbeitsbranch vorhanden. G02 hat getrennte Prüfpfade. `MainViewModel.kt` wurde für G03 lesend geprüft. Eine spätere Zuteilung für Änderungen daran muss die Projektzentrale mit MH-02-FIX exklusiv koordinieren und den fachlichen Diff danach erneut prüfen. [Dateizuständigkeiten][owners] · [Koordination][coord] · [MH-02-Draft][mh02] · [MH-02-FIX][mhfix]

Geprüft wurden die im Auftrag genannten Projektdateien, die ergänzenden Grundlagen aus `AGENTS.md` und die Quellpfade unten. Die in den Projektunterlagen genannten Originaldateien aus Chat 19 waren im bereitgestellten Bibliotheksverzeichnis nicht verfügbar. Grundlage dieser Prüfung waren der vollständige vorliegende G03-Auftrag, seine versionierte Freigabe und der gepinnte Quellstand. [Sicherheitsprüfung][review] · [Strategiebeschlüsse][strategy] · [Ausführungsbrief][execution]

## Quellpfad vom Entwurf zum Insert

| Abschnitt | Beobachtung am Basis-SHA | Quellbeleg |
| --- | --- | --- |
| Einzelbild | Die Kamera erzeugt einen temporären Pfad und übergibt das Foto an `fromImages`. Ein einzelner Galerie- oder Datei-URI läuft über `handleUris → fromUris → fromUri`. Ein Bildtyp wird zu einem `PendingDoc` mit einer Bilddatei und JPEG-MIME. | [Kamera und Dateiauswahl][intake] · [Einzel-URI][uri] · [Bildentwurf][images] |
| Einzelnes PDF | `fromUri` kopiert die Quelle in den Cache und erzeugt nach der Textauswertung einen PDF-Entwurf mit einer Datei. Der einfache Commit-Zweig speichert die erste Datei und übernimmt den MIME-Typ. | [PDF-Eingang][pdf] · [Commit-Zweige][commit] |
| Bildstapel | Mehrfachauswahl ohne offenen Entwurf geht in den Sammelimport. Die bestätigte Gruppierung speist die Warteschlange. Bei mehreren Teilen erstellt `merge` einen Bildentwurf und rendert PDF-Teile zu Seitenbildern. Beim Anhängen konvertiert `appendFiles` bei Bedarf das Basis-PDF. Für einen Entwurf mit mehr als einem Bild erzeugt `commit` ein temporäres PDF und speichert es als eine verschlüsselte Datei. Die Einheit ist ein Entwurf beziehungsweise eine Gruppe. Getrennte Gruppen werden einzeln gespeichert. | [Sammelimport][batch-start] · [Gruppierung][batch-dialog] · [Warteschlange][queue] · [Anhängen und Zusammenfügen][merge] · [Commit-Zweige][commit] |
| Entwurfsprofil | `PendingDoc` enthält Dateien und Dokumentmetadaten. `draft` und `queue` werden ohne Personenschlüssel gehalten, der Dialogschlüssel ist `draftSerial`. Der Host gibt die aktuell ausgewählte Person weiter, im Gruppierungsdialog als Anzeigename. Beim Anlegen des `Document` setzt der Bestätigungsdialog keine Ziel-ID. Ein eigener Wechselpfad setzt `_personId.value` und speichert die Auswahl in den Einstellungen. | [Entwurfstyp][pending] · [Compose-Zustand][state] · [Dialog][draft-dialog] · [Bestätigung][confirm] · [Host][host] · [Profilauswahl][person-bar] · [ViewModel-Wechsel][select] |
| Datei und Insert | `store` schreibt per `EncryptedFile` unter `filesDir/docs_enc`. Bei Erfolg entfernt `commit` das Zwischen-PDF des Stapels und ruft `discard` für die Entwurfsdateien auf. Die UI übernimmt Dateiname und MIME. Das ViewModel überschreibt `Document.personId` mit `_personId.value` unmittelbar vor `DocumentDao.insert`. Der DAO verwendet `@Insert` und liefert die generierte ID zurück. Erst danach schließt die UI den Einzelentwurf bzw. zählt das Stapeldokument als gespeichert. Die Dokumentliste ist nach aktuell aktiver ID gefiltert. | [Speicher und Verschlüsselung][store] · [Commit und Discard][commit] · [Speicheraktion][save] · [ViewModel/DAO][vm-insert] · [Room-Insert][dao] · [Listenfilter][docs-flow] |
| Verwerfen | Einzelabbruch oder Überspringen löscht die Dateien des aktiven Entwurfs. „Restliche verwerfen“ löscht zusätzlich die Warteschlange. Abbruch im Gruppierungsdialog löscht dessen eingelesene Entwürfe. `discard` ruft `File.delete()` für die übergebenen Entwurfsdateien auf und wertet die Rückgabewerte nicht aus. | [Entwurf verlassen][draft-dialog] · [Stapel abbrechen][cancel-batch] · [Gruppierungsdialog][batch-dialog] · [Discard][commit] |

## Synthetische Szenarien und Voraussetzungen

Für die Einordnung stehen die erfundenen IDs `10101` (Entwurfsprofil A) und `20202` (Profil B) sowie temporäre Platzhalter `input.jpg`, `input.pdf`, `page-1.jpg` und `page-2.jpg` in einem isolierten Testverzeichnis. Die folgenden Folgen sind aus dem Quellpfad abgeleitet. Die Vertragsprüfung führt diese Abläufe nicht aus.

| Szenario | Voraussetzung und mögliche Folge |
| --- | --- |
| Einzelner Erfolg | Lesbare Entwurfsdateien, erfolgreicher verschlüsselter Schreibvorgang, erfolgreicher Insert und unverändertes Profil A. Pro Speichervorgang sieht der Pfad eine dauerhafte Datei und einen neuen Eintrag mit ihrem Namen für A vor. Bei gruppiertem Bildstapel ist die Datei ein PDF. |
| Abbruch vor dem Commit | „Abbrechen“, „Überspringen“ oder „Restliche verwerfen“ erreicht den jeweiligen Callback, bevor ein Speichervorgang gestartet wurde. Der Pfad versucht nur Entwurfsdateien zu löschen und führt für den verworfenen Entwurf keinen Insert aus. Bereits gespeicherte Gruppen bleiben erhalten. Bei Abbruch während der Eingangsverarbeitung oder bei fehlgeschlagenem Löschen können Cache-Dateien bis zur späteren Bereinigung verbleiben. |
| Fehler beim Dateischreiben | Die Erzeugung des Zwischen-PDF oder das Kopieren in den verschlüsselten Zielpfad bricht ab. Die auf Erfolg folgenden Löschschritte werden möglicherweise nicht erreicht. Nach Öffnung des verschlüsselten Zielpfads fehlt im Schreibpfad ein expliziter Rollback eines teilweise geschriebenen Ziels. Die tatsächlichen Restdateien hängen vom Fehlerzeitpunkt und der Speicherbibliothek ab. |
| Fehler nach Dateiablage | Die verschlüsselte Datei wurde geschrieben und `addDocumentNow` scheitert vor einem wirksamen Insert. Der Catch meldet den Fehler ohne Kompensation. Der Entwurf bleibt sichtbar, obwohl seine Originale nach erfolgreichem `commit` bereits verworfen wurden. Bei unklarem DAO-Ausgang muss geprüft werden, ob eine Zeile bereits vorliegt, bevor der Datei eine fehlende Referenz zugeschrieben wird. |
| Coroutine-Abbruch oder Prozessende vor dem Insert | Wird die Coroutine nach dem Dateischreiben und vor dem Insert tatsächlich abgebrochen, kann die verschlüsselte Datei bestehen bleiben. Dazu zählt auch eine Abbruchgrenze bei der Rückkehr aus `withContext(Dispatchers.IO)`. Ein Prozessende kann den Pfad vor der Rückgabe des Dateinamens oder vor dem DAO unterbrechen. Der Startup-Effekt räumt `cacheDir/docs` auf. `filesDir/docs_enc` wird dadurch nicht abgeglichen. |
| Doppelte Auslösung und Wiederholung | Die Bestätigung prüft den Titel, setzt im Save-Pfad keinen Bearbeitungszustand und startet je Aufruf eine Coroutine. Wenn beide Aufrufe die Entwurfsdaten rechtzeitig lesen, sind zwei Ablagen mit zwei generierten IDs möglich. Wenn ein Aufruf die Eingaben bereits verworfen hat, kann der andere scheitern. Eine Wiederholung aus dem weiter sichtbaren Dialog kann an den entfernten Eingaben scheitern. Erneutes Importieren verwendet neue Eingaben, aber der Pfad führt keinen Abgleich mit einem vorherigen Versuch durch. Die mögliche Reihenfolge ist ungetestet. |
| Profilwechsel während der Verarbeitung | Der Entwurf oder eine Gruppe entsteht im Kontext A. Ist vor der Auswertung im ViewModel B aktiv und gelingt der Insert, wird die Zeile mit B geschrieben. Ein Wechsel erst nach der Auswertung ändert die bereits gebildete Kopie nicht. Mehrere vorsortierte Gruppen können daher abhängig vom Zeitpunkt unterschiedliche Ziel-IDs erhalten. Ob die modale UI einen konkreten Wechsel zulässt, wurde nicht ausgeführt. |

Weiterführende Quellbelege zum Fehlerfenster und zum Abgleich von Dateien und Zeilen. [Dateischreiben][store] · [Catch und Ablauf][save] · [Startbereinigung][clear] · [Pfad der temporären Dateien][dirs] · [Bestätigung ohne Sperre][confirm] · [Generierte Dokument-ID][entity]

Zwei angrenzende Pfade beeinflussen die spätere Abnahme. Bei einer ausdrücklich gewählten Zuordnung zu einem bestehenden Schreiben wird `markDraftSigned` vor `onSave` angestoßen und kann Notizen am bestehenden Entwurf und zugehörige Aufgaben aktualisieren. Der Dialog kann vor `onSave` außerdem einen Messwerte-Job vormerken. Beides bleibt für den reinen Dokumenttest deaktiviert. Für die Zuordnungsoption ist separat zu prüfen, ob ein fehlgeschlagener Dokumentcommit den Altbestand unverändert lässt. Der Backup-Pfad enumeriert `storedNames` aus dem Dateiverzeichnis und bindet die Aufzählung nicht an die Dokumenttabelle. Eine lesbare Datei ohne Zeile kann dadurch bei einem späteren Backup berücksichtigt werden. [Zuordnungsoption][link] · [Reihenfolge der Bestätigung][confirm] · [Bestandsänderung][signed] · [Backup-Aufzählung][backup]

## Ausgeführte Quellvertragsprüfungen

Python 3.12.14, ausschließlich Standardbibliothek. Die Suite liest die tatsächlichen Kotlin-Dateien. Sie prüft auf Quelltextmuster und deren Reihenfolge innerhalb der einschlägigen Blöcke. Vier Negativkontrollen verändern nur Text im Speicher. Sie prüfen, dass ein vorgezogener DAO-Aufruf, eine explizite Ziel-ID mit spätem Aufruf nur im Kommentar, eingefügte Kompensation und eine passende Catch-Meldung in einem fremden Block die jeweiligen Ist-Verträge verletzen. Die Suite charakterisiert auch bekannte Defizite. Ihr grünes Ergebnis belegt keine Behebung. [Vertragstests][tests]

```sh
git ls-remote origin HEAD refs/heads/entwicklung/sunny-2 refs/heads/codex/work01g-g03-pruefung
git diff --name-status 52447c2a27e79c076b4e3fa9553418eb67b0e4c6 5afe03ce354b38dd9a3c5aba3cd043a7391a3585
git diff --exit-code 523aad3a058c13908d96e97cd285b1f76270fe9b 5afe03ce354b38dd9a3c5aba3cd043a7391a3585 -- ':!docs/**'
git diff --exit-code 52447c2a27e79c076b4e3fa9553418eb67b0e4c6 5afe03ce354b38dd9a3c5aba3cd043a7391a3585 -- ':!docs/**'
python3 tools/work01g/g03/test_contract.py --junit /tmp/work01g-g03.xml
python3 - <<'PY'
import xml.etree.ElementTree as ET
suite = ET.parse("/tmp/work01g-g03.xml").getroot()
keys = ("tests", "errors", "failures", "skipped")
cases = suite.findall("./testcase")
counts = (len(cases), *(len(suite.findall(f"./testcase/{tag}"))
                         for tag in ("error", "failure", "skipped")))
assert tuple(int(suite.get(key)) for key in keys) == counts
assert counts == (15, 0, 0, 0)
assert len({case.get("name") for case in cases}) == counts[0]
negative = sum(case.get("name").startswith("test_negative_") for case in cases)
assert negative == 4
print(dict(zip(keys, counts)), f"negative_controls={negative}")
PY
```

Die erzeugte Datei wurde mit `xml.etree.ElementTree` geöffnet. Die Zähler des Wurzelelements wurden mit den tatsächlichen `testcase`-, `error`-, `failure`- und `skipped`-Elementen abgeglichen. Alle Testnamen waren eindeutig.

| XML-Tests | Fehler | Fehlschläge | Übersprungen |
| ---: | ---: | ---: | ---: |
| 15 (11 Quellverträge, 4 Negativkontrollen) | 0 | 0 | 0 |

Kein Nachweis für Android-Ausführung, Verschlüsselungsbibliothek, Room-Transaktionsausgang, Coroutine-Scheduling, Erreichbarkeit im UI oder Wiederanlauf nach Prozessende. Es wurden keine App-Builds, Geräte, echten Dokumente oder Datenbanken für diese Prüfung verwendet.

## Spätere kontrollierte Fehler-Injektion

Erst nach separater Freigabe den tatsächlichen Importpfad in einer isolierten Testumgebung mit temporären Dateien, separatem Testdatenspeicher und den synthetischen Profilen A/B aufrufen. Eine nur im Test verfügbare Synchronisationsstelle soll nach Rückkehr aus `DocumentStore.commit` und unmittelbar vor `addDocumentNow` kontrolliert anhalten. Am Haltepunkt müssen für den Versuch die neue Datei vorhanden und die neue Zeile abwesend sein. Anschließend deterministisch fortsetzen, einen Fehler auslösen oder die Coroutine abbrechen. So lässt sich auch ein Profilwechsel zwischen den Schritten prüfen. Ein gesonderter Fall muss ein Prozessende und die Wiederaufnahme an derselben Commit-Grenze abdecken, weil der Catch beim Prozessende nicht ausgeführt wird. Ergänzend den unbekannten Ausgang nach bestätigtem Insert und eine Wiederholung prüfen. Keine Synchronisation über Wartezeiten. [Fundstelle des Übergangs][save]

1. Vor jedem Fall Dateinamen, Prüfsummen und Zeilen beider synthetischer Profile einschließlich bestehender Dokumente erfassen. Den Erfolg für Einzelbild, Einzel-PDF und gruppierten Bildstapel jeweils einmal ohne Unterbrechung prüfen.
2. Für jeden erfolgreich abgeschlossenen Import genau eine neue dauerhafte Datei und genau eine passende neue Zeile für die bestätigte Person verlangen. Bei Wechsel darf der Auftrag gemäß später festgelegtem Vertrag am ursprünglichen Profil festhalten oder kontrolliert abbrechen.
3. Bei einem Fehler vor bestätigtem Insert nach Abbruch beziehungsweise Wiederanlauf auf null neue Zeilen, insbesondere in B, und null dauerhafte Dateien ohne Referenz prüfen. Bei unklarem Insert-Ausgang anhand der Testdatensätze feststellen, ob die neue Datei bereits referenziert ist. Bei Wiederholung und paralleler Bestätigung desselben Auftrags darf höchstens ein konsistentes Datei-Zeilen-Paar bestehen bleiben.
4. Bestehende Zeilen, Dateinamen und Prüfsummen einschließlich tatsächlich referenzierter Dateien müssen in jedem Fall mit der Ausgangsliste übereinstimmen. Eine spätere Kompensation oder Wiederanlauflogik darf nur eindeutig dem eigenen fehlgeschlagenen Auftrag zuordenbare Artefakte berühren.

Der Entwurf für den späteren FIX muss eine explizite, unveränderliche Zielprofilbindung, eine Wiederholungsregel pro Auftrag und eine Wiederaufnahme bei Unterbrechung zwischen Datei und DAO vorsehen. Vor einer Änderung an `addDocumentNow` sind auch die Aufrufer für Schreiben und Vitalberichte relevant. Die G03-Pfadprüfung liefert keinen Auftrag zur Änderung dieser Aufrufer. [Schreiben][letter] · [Vitalbericht][vital] · [MH-02-FIX-Zuständigkeit][mhfix]

## Änderungsumfang und Rücknahme

Die beiden neuen Dateien sind `tools/work01g/g03/test_contract.py` und `docs/work-01-g/G03-PRUEFBERICHT.md`. `git diff --check` und `git diff --name-status 5afe03ce354b38dd9a3c5aba3cd043a7391a3585 HEAD` prüfen den Draft-Diff. Vor einer Integration genügt das Schließen des Drafts. Falls später separat integriert, lassen sich bei zwei Einzelcommits zuerst der Berichtscommit und dann `1c5abdcc37b16fd6170cb35b6566f8f38e06c941` mit `git revert` rückgängig machen. Bei Squash-Integration genügt der Revert des Squash-Commits.

[compare]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/compare/52447c2a27e79c076b4e3fa9553418eb67b0e4c6...5afe03ce354b38dd9a3c5aba3cd043a7391a3585
[go]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/56fe12df744e582edfadb35cd209b7a81aaecb01/docs/PROJECT_STATUS.md
[owners]: ../FILE_OWNERSHIP.md
[coord]: ../WORK-01-G-MH-COORDINATION.md
[mh02]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/pull/23
[mhfix]: ../work-02/CODEX-MH-02-FIX.md
[review]: ../WORK-01-G-SECURITY-REVIEW.md
[strategy]: ../WORK-01-G-STRATEGY-DECISIONS.md
[execution]: ../WORK-01-G-EXECUTION-30NOV.md
[tests]: ../../tools/work01g/g03/test_contract.py
[intake]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/DocumentScreen.kt#L299-L365
[uri]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/media/DocumentStore.kt#L339-L340
[images]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/media/DocumentStore.kt#L155-L173
[pdf]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/media/DocumentStore.kt#L378-L399
[batch-start]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/DocumentScreen.kt#L203-L251
[batch-dialog]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/DocumentScreen.kt#L552-L575
[queue]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/DocumentScreen.kt#L162-L193
[merge]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/media/DocumentStore.kt#L261-L326
[pending]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/media/DocumentStore.kt#L28-L40
[state]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/DocumentScreen.kt#L99-L135
[draft-dialog]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/DocumentScreen.kt#L579-L605
[confirm]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/DocumentScreen.kt#L968-L993
[host]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/HelferApp.kt#L540-L612
[person-bar]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/PersonBar.kt#L35-L60
[select]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/MainViewModel.kt#L1132-L1139
[store]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/media/DocumentStore.kt#L60-L71
[commit]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/media/DocumentStore.kt#L114-L132
[save]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/DocumentScreen.kt#L606-L627
[vm-insert]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/MainViewModel.kt#L885-L894
[dao]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/data/Daos.kt#L192-L211
[docs-flow]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/MainViewModel.kt#L48-L61
[cancel-batch]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/DocumentScreen.kt#L195-L201
[clear]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/HelferApp.kt#L292-L298
[dirs]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/media/DocumentStore.kt#L46-L55
[entity]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/data/Entities.kt#L260-L281
[link]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/DocumentScreen.kt#L800-L823
[signed]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/MainViewModel.kt#L896-L906
[backup]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/backup/Backup.kt#L128-L139
[letter]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/LetterScreen.kt#L480-L496
[vital]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/5afe03ce354b38dd9a3c5aba3cd043a7391a3585/app/src/main/java/de/meinhelfer/tag/ui/VitalReport.kt#L165-L180
