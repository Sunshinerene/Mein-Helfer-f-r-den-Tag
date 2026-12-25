# Testergebnisse

Historische Nutzerberichte (nicht unabhängig verifiziert): Room-Schema, reguläres Backup, falsches Passwort, abgeschnittene und beschädigte Sicherung sowie zehn Prozessabbruchtests bestanden.

Neue Tests mit Commit, APK-Version, Testfall, Soll/Ist und Ergebnis dokumentieren. Ein grüner Build ersetzt keinen Gerätetest.

## Referenz v1.0
Build #28, Commit 36003ae44a175afe0c48436dd2df47ad66b266d5: 29/29 laut Nutzer bestätigt, einschließlich Parallelinstallation und Datentrennung. Einzelprotokoll siehe docs/devtools-v1.0.md im Entwicklungszweig. Keine neuen Tests in dieser Dokumentationsrunde.

## CODEX-6A – unabhängige CI 26.11.2026
Run https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/actions/runs/45890435686, Head 67138b24a6611813dbc5a9e5e86c9a6e09ac9194, Job 140151466391. Gradle 8.11.1, clean test, JUnit-Auswertung im Joblog direkt geprüft: 110 Tests, 0 failures, 0 errors, 0 skipped. Artefakt-Upload erfolgreich. Warnung: upload-artifact@v5 zielt auf Node 20, Runner nutzt Node 24; Wartung offen. Kein echter Modell-/Gerätetest. Post-Merge-CI separat prüfen.


## 2026-11-27 – CODEX-6B.1 accepted
Owner GO in Chat 00; PR #8 merged into entwicklung/sunny-2 at 3b20278e408741f2ec18c908a0c42c9c92160956, reviewed head 00d1f0154fb87dd7a9a8a84c225c31adb8d62201. Independent CI run 45900020601: 131 tests, zero failures/errors/skips; build 42s. Three files exclusively sunny-core; 110 baseline tests unchanged, 21 new synthetic tests. No Android changes. Post-merge CI pending. 6B.2 must enforce shared exclusive model access including import/delete, quarantine backend after uncertain cleanup, and verify cooperative cancellation; 6B.3 real device evidence required. No native runtime/device acceptance yet. Steps 4/5 remain open. Next 6B.2 scope requires separate approval.

## 24.12.2026 – ANDROID-07, Bestandsaufnahme abgenommen

| Prüfpunkt | Beleg und Ergebnis |
|---|---|
| Isolation | Sichtprüfung der Projektleitung vom 20.12. einschließlich Übergabe aus 00/2. Actions als deaktiviert dokumentiert, Webhooks und Deploy-Keys ohne gemeldete Auffälligkeiten. Keine erneute administrative API-Prüfung dieser Einstellungen. |
| Einstellungen des Testrepos | Screenshots zeigen keine Actions-Secrets oder -Variablen auf Repository- oder Umgebungsebene, keine Umgebungen, keine weiteren direkten Mitstreiter oder sichtbaren Einladungen und keine klassischen Branchregeln. Die alte Tags-Seite verweist auf Regelwerke. |
| Connector, Variante B | Am 24.12. nach Speicherung per GitHub-Integration erneut geprüft. Soll und Ist stimmen überein, Modus `selected`, genau fünf vereinbarte Repositories einschließlich Testrepo. |
| Testbestand per GitHub-API | ID `1490523290`, öffentlich. Einzige Ref `refs/heads/main` auf `7b2a07948a55ff0f692a50e0da59582b723c79d3`, nur `README.md`. Keine Tags, sichtbaren Regelwerke, offenen PRs, Releases oder Actions-Läufe. |
| Rollen und Schutz | Vorgesehenes Konto hat die Rolle `admin`. Beide produktiven S1-Regelwerke sind `disabled`. Keine Aussage zur wirksamen Bypass-Konfiguration künftiger Testregeln. |

Die Abfrage der Läufe belegt nur deren Anzahl. Authentifizierter Git-Transport, Schreib- und Löschrechte, serverseitige Ablehnungen sowie Bereinigung sind offen. Keine APK betroffen. S1.5b bleibt bei 0/12.

## 24.12.2026 – ANDROID-08, Konfigurationsprüfung

| Gegenstand | Nachweis | Befund |
|---|---|---|
| Branch | Screenshots und GitHub-API | Nach Korrektur ist die lineare Historie aus und der Schutz gegen Force-Pushes ausgewählt. Die gespeicherten Werte entsprechen dem Soll. Abweichung im Ablauf durch vorzeitiges Speichern. |
| Tag | Screenshot und Bestätigung der Projektleitung | Disabled, Bypass-Liste leer, zwei getrennte Ziele. Nur Restrict updates, Restrict deletions und Block force pushes ausgewählt. Beide vollständigen Namen laut Rückmeldung, Endungen im Screenshot abgeschnitten. Kein gespeichertes Tag-Regelwerk sichtbar. |
| Bestand | GitHub-API | Testrepo enthält nur die Ref `main` auf `7b2a07948a55ff0f692a50e0da59582b723c79d3`. Keine Tags, offenen PRs, Releases oder Actions-Läufe. Beide produktiven S1-Regelwerke deaktiviert. |

Kein Nachweis der Schutzwirkung oder der Rechte des späteren Git-Akteurs. Keine Ausführung der zwölf Testfälle.

<a id="android-09"></a>
## 25.12.2026 – ANDROID-09, erneute Isolationsprüfung

**Testrepo.** GitHub bestätigt `Sunshinerene/Sunny-S1-Protection-Test`, ID `1490523290`, öffentlich. Einzige Ref `refs/heads/main` auf `7b2a07948a55ff0f692a50e0da59582b723c79d3`, nur `README.md`. Keine Tags, offenen PRs, Releases oder Actions-Läufe. Der Connector ist auf die fünf vereinbarten Repositories begrenzt, darunter das Testrepo. Das vorgesehene Konto hat die Rolle `admin`.

Einziger sichtbarer Regelsatz ist `Sunny-S1-Test-Branch`, ID 30459237, unverändert seit 24.12.2026 um 23:50 Uhr MEZ. Status `disabled`, Ziel ausschließlich `refs/heads/s1-test-20261209-branch`, keine Ausnahmen oder Bypass-Einträge. Regeln `deletion` und `non_fast_forward`. Die Durchsetzung und die Rechte des späteren Git-Akteurs bleiben ungeprüft.

**Grenzen.** Der Connector bietet hier keinen Zugriff auf die administrativen Übersichten für Actions-Einstellungen, Webhooks, Deploy-Keys und Umgebungen. GitHub meldet für `main` den Status `protected=false`, die Detailabfrage zum klassischen Branchschutz liefert HTTP 403. Die ältere Sichtprüfung bleibt als historischer Beleg erhalten. Die aktuelle administrative Bestätigung einschließlich Apps, Secrets, Variablen und Mitstreitern steht aus. Es wurden keine geheimen Werte abgerufen.

**Entwicklungsrepo vor DOC-002.** Beide S1-Regelwerke 29090187 und 29090176 sind deaktiviert, ohne Bypass-Einträge. Acht Workflow-Dateien auf dem Integrationsbranch, Git-Tree `a69a0df34627de46a4c6cdab122b4407f106dc7b`. Von 296 sichtbaren Läufen sind zwei schon länger offen. Lauf 47900176931 steht auf `queued`, Signierlauf 46282804676 auf `waiting`. Beide sind bereits in früheren Prüfungen erfasst. Kein Eingriff in die Läufe.

| Vergleichsmenge | Anzahl | Felder in Reihenfolge | SHA-256 |
|---|---:|---|---|
| Branches ohne Integrationsbranch | 39 | ref, object.sha | `36c077c098c01abe9ff985038501ade16058c7ad3c5abd48ea8715a451d3d63f` |
| Tags | 100 | ref, object.sha | `ebe902e5f608d83d5d01a86d6337fbdc15504ad610ce2171c4f7b62f9aef2b9f` |
| Actions-Läufe | 296 | id, run_attempt, status, conclusion, head_sha | `59932aee670a62b75c3059bc042f2185de09eb90436989568259651a8ae75319` |
| Releases | 99 | id, tag_name, updated_at | `6141a3de77f963a333b11c5ccf849e1fc8ecc8bf89e2bb91181e0137f4e4984d` |

Pro Eintrag eine UTF-8-Zeile mit Tabulator als Feldtrenner und LF am Ende. Fehlende conclusion als Bindestrich darstellen. Die Zeilen je Menge byteweise aufsteigend sortieren und zusammen hashen. Nur Branches und Tags berücksichtigen, keine PR-Refs. Der 40. Branch `entwicklung/sunny-2` stand vor diesem Dokumentationscommit auf `cc96de92119c9ccfed884c9eade543c9e924e11e`. Seine Fortschreibung anhand der Commit-Diffs gesondert prüfen.

Dies ist eine Momentaufnahme für die Vorbereitung. Sie ersetzt weder den fehlenden Vorabvergleich vor der Branch-Speicherung noch den späteren Vorher-Nachher-Vergleich für E01/E02. Kein Fall ausgeführt.

<a id="android-09-sichtpruefung"></a>
### 25.12.2026 – ANDROID-09, administrative Sichtprüfung und Nachkontrolle

Die Projektleitung hat die Einstellungsübersichten des Testrepos zwischen 00:52 und 00:59 Uhr MEZ vorgelegt. Die Sichtprüfung ergänzt die API-Abfragen bei den zuvor nicht abrufbaren Einstellungen.

| Bereich | Befund auf den Screenshots |
|---|---|
| GitHub Actions | „Aktionen deaktivieren“ ausgewählt |
| Webhooks und Deploy-Keys | Keine Repository-Webhooks aufgeführt, keine Deploy-Keys |
| GitHub Apps | Ausschließlich ChatGPT Codex Connector aufgeführt |
| Direkter Zugang | 0 weitere Mitstreiter, keine sichtbaren Einladungen |
| Actions-Secrets und -Variablen | Jeweils keine Einträge auf Repository- oder Umgebungsebene |
| Umgebungen | Keine vorhanden |
| Klassischer Branchschutz | Keine klassischen Regeln aufgeführt |

Die erneute GitHub-Abfrage bestätigt für das Testrepo 1490523290 ausschließlich `main` am dokumentierten Initialstand mit `README.md`. Keine Tags, offenen PRs, Releases oder Actions-Läufe. Nur Regelwerk 30459237 ist vorhanden, unverändert deaktiviert und ohne Bypass-Einträge. Der Connector bleibt auf die fünf vereinbarten Repositories eingestellt.

Vor der Fortschreibung von `eb49b034f85d78252fe75c169416f18cc02dd570` stimmen alle vier oben dokumentierten Prüfsummen überein. Beide produktiven Regelwerke sind deaktiviert. Der Workflow-Verzeichnisbaum ist unverändert. Die zwei bekannten offenen Läufe behalten ihren Status. Die Gegenprüfung belegt den aktuellen Bestand. Die Durchsetzung der Regeln sowie Schreib- und Löschrechte bleiben ungeprüft.

<a id="android-10"></a>
## 25.12.2026 – ANDROID-10, Konfigurationsprüfung bestanden

Nachweis durch die GitHub-Ansichten der Projektleitung und unabhängige Abfrage der Regelliste und beider Detaildatensätze im Testrepo `Sunshinerene/Sunny-S1-Protection-Test` (ID 1490523290). GitHub führt die Tag-Regel seit 01:15:58 Uhr MEZ. Gegenüber dem dokumentierten Ausgangsstand kam nur diese Regel hinzu.

| Merkmal | Sunny-S1-Test-Branch | Sunny-S1-Test-Tag |
|---|---|---|
| ID und Typ | 30459237, branch | 30464408, tag |
| Status | disabled | disabled |
| Exakte Ziele | `refs/heads/s1-test-20261209-branch` | `refs/tags/s1-test-20261209-tag-a` und `refs/tags/s1-test-20261209-tag-b` |
| Regeln | `deletion`, `non_fast_forward` | `deletion`, `non_fast_forward`, `update` |
| Ausschlüsse und Bypass-Liste | beide leer | beide leer |

Die Branchregel hat weiterhin den Änderungszeitpunkt vom 24.12. um 23:50:31 Uhr MEZ. Es gibt keine weiteren sichtbaren Regelwerke. Die einzige Ref ist `refs/heads/main` auf `7b2a07948a55ff0f692a50e0da59582b723c79d3`. Der Baum enthält nur `README.md`. Keine Tags, offenen PRs, Releases oder Actions-Läufe. Damit passt die Anzeige „0 Ziele“ zu beiden Zieldefinitionen.

Die produktiven Regelwerke 29090187 und 29090176 sind unverändert deaktiviert. Die vier [Prüfsummen aus ANDROID-09](#android-09) stimmen für 39 weitere Branches, 100 Tags, 296 Workflow-Läufe und 99 Releases überein. Der Integrationsbranch stand vor diesem Nachtrag auf `4132f28c83e9a3b6ddf6280bc93a340f8d965b87`. Der Baum der acht Workflow-Dateien ist unverändert. Lauf 47900176931 steht weiterhin auf `queued`, Signierlauf 46282804676 auf `waiting`.

Die Prüfung erfasst die Konfiguration. Die tatsächliche Durchsetzung, die Rechte des späteren Git-Akteurs und die Bereinigung sind offen. Keine Wertung als E01/E02 oder sonstiger Schutztest.

<a id="android-11"></a>
## 25.12.2026 – ANDROID-11, Bereitschaft geprüft

**Planung für 12/12 Fälle, Ausführung 0/12.** GitHub bestätigt im Testrepo 1490523290 die Rolle `admin` für das vorgesehene Eigentümerkonto. Regelwerke 30459237 und 30464408 stimmen einschließlich Änderungszeiten mit [ANDROID-10](#android-10) überein. Beide sind deaktiviert, ohne Bypass-Einträge. `current_user_can_bypass=never` bezieht sich auf den Abfragekontext. Die spätere Git-Sitzung in Termux ist ungeprüft.

Nur `main` auf dem bekannten Initialcommit mit README. Keine Tags, offenen PRs, Releases oder Actions-Läufe im Testrepo. Administrative Angaben zur Isolation stammen aus der bisherigen Sichtprüfung. Vor Ausführung aktualisieren.

Beide produktiven Regelwerke bleiben deaktiviert. Alle vier [Vergleichswerte aus ANDROID-09](#android-09) stimmen vor DOC-002 überein. Weiterhin 39 weitere Branches, 100 Tags, 296 Läufe und 99 Releases. Der Workflow-Baum ist unverändert. 47900176931 bleibt `queued`, 46282804676 bleibt `waiting`. Der Connector unterstützt hier die separate Abfrage aktiver Regeln über `rules/branches` für den Integrationsbranch nicht. Der Branchdatensatz meldet `protected=false` und `protection.enabled=false`. Die Regelliste einschließlich übergeordneter Regeln enthält ausschließlich die beiden deaktivierten S1-Regelwerke.

B05 und T05 erfordern praktische Nachweise. B01–B04 und T01–T04 benötigen zusätzlich die geprüfte aktive Testkonfiguration und ihre jeweiligen Ausgangs-Refs. E01 und E02 benötigen ein neues vollständiges Vorher-Nachher-Protokoll. Die jetzige Momentaufnahme zählt für keinen Fall als Durchführung.

<a id="android-12"></a>
## 25.12.2026 – ANDROID-12, Vorprüfung außerhalb des Geräts

Bash 5.2.37, Git 2.56.1, Linux. 20 von 20 synthetischen Prüfungen lieferten genau die erwartete Statuszeile und den erwarteten Exitcode, ohne Fehlerausgabe. Zwei unauffällige Konfigurationen lieferten OK. Die übrigen 18 Fälle stoppten bei einer abweichenden Git-Auflösung, Umgebungsvariablen, Hinweisen auf Anmeldedateien, Einbindungen, URL-Umschreibungen, alternativen Zielen, HTTP-Headern, Anmeldehilfen, automatischen Aktionen oder fehlerhafter Konfiguration. Die Prüfung deckt die ausgewählten Beispiele ab. Sie belegt weder den Zustand des Android-Geräts noch eine Schutzwirkung von GitHub.

GitHub vor DOC-002 wie bei ANDROID-11. Testrepo nur mit dem unveränderten Initialstand auf `main`, keine Tags, offenen PRs, Läufe oder Releases. Beide Testregeln unverändert deaktiviert. Die vier [Vergleichswerte](#android-09) im Entwicklungsrepo stimmen überein. Lauf 47900176931 bleibt `queued`, Signierlauf 46282804676 bleibt `waiting`. Kein Ergebnis für S1.5b.

<a id="android-12-geraet"></a>
## 25.12.2026 – ANDROID-12, Befund auf dem Gerät

**PASS für die lokale Vorprüfung.** Die von der Projektleitung vorgelegte Termux-Ansicht zeigt nach dem Prüfblock die eigenständige Ausgabe `A12 OK` und die Rückkehr zur Eingabeaufforderung. Der Block meldete keinen Treffer für die geprüften Umgebungsvariablen, Ablageorte und Git-Vorgaben. Der Nachweis beruht auf der angezeigten Ausgabe. Er belegt weder eine vollständig leere Anmeldeumgebung noch den Zustand einer späteren Arbeitskopie oder wirksame Schreibrechte.

GitHub-Gegenprüfung vor DOC-002 wie bei ANDROID-11. Im Testrepo liegt nur `main` auf dem bekannten Initialcommit. Keine Tags, offenen PRs, Läufe oder Releases. Regelwerke 30459237 und 30464408 unverändert deaktiviert, keine Bypass-Einträge. Beide produktiven Regelwerke ebenfalls unverändert deaktiviert. Alle vier [Vergleichswerte aus ANDROID-09](#android-09) stimmen überein. Kein Fall aus S1.5b ausgeführt.

<a id="android-13"></a>
## 25.12.2026 – ANDROID-13, Vorprüfung ohne Gerät

GitHub liefert für ID 1490523290 das öffentliche Testrepo `Sunshinerene/Sunny-S1-Protection-Test`. Die einzige Ref ist `refs/heads/main` auf `7b2a07948a55ff0f692a50e0da59582b723c79d3`. Einziger Eintrag im Baum ist `README.md`. Keine Tags, offenen PRs, Releases oder Actions-Läufe. Beide Testregeln unverändert deaktiviert. Die vier [Vergleichswerte aus ANDROID-09](#android-09) im Entwicklungsrepo stimmen vor DOC-002 überein.

**Lokale Simulation mit Git 2.56.1 unter Linux.** Eigener HTTPS-Server auf Loopback mit synthetischem Git-Repository, zusätzlichem Branch und Tag. Für diesen Versuch wurden Zieladresse, Commit-ID, Programmpfad und lokales Testzertifikat an die Simulation angepasst. Alle zehn Fälle lieferten das erwartete Ergebnis. Im Erfolgsfall enthielt das neue Verzeichnis nur `.git` und hatte den Modus 0700. Nur der erwartete Branch und sein Gegenstück unter `origin` wurden übernommen. Ein belegter Zielordner stoppte den Ablauf vor dem Netzwerkzugriff. Die übrigen Abbruchfälle waren abweichende Commit-ID, anderes Push-Ziel, Hook-Verzeichnis, eigener Hook-Pfad, zusätzlicher Tag, zweites Remote, HTTP-Weiterleitung und Anmeldeanforderung. Der Testserver sah keine Anmeldedaten oder Push-Anfrage.

Diese Simulation belegt die Prüflogik. Der tatsächliche anonyme Klon auf dem Android-Gerät und dessen lokaler Zustand sind noch offen. Keine Wertung für S1.5b.

<a id="android-13-geraet"></a>
## 25.12.2026 – ANDROID-13, Ergebnis auf dem Gerät

**PASS für den anonymen Klon und die geprüften lokalen Einstellungen.** Die vorgelegte Termux-Ansicht zeigt nach Ausführung des Prüfblocks die Ergebniszeile `A13 OK` und die Rückkehr zur Eingabeaufforderung. Der Nachweis auf dem Gerät beruht auf dieser Ausgabe. Im isolierten Prozess stimmen HEAD auf `main` und `refs/remotes/origin/main` mit dem erwarteten Commit überein. Der Baum enthält nur `README.md`, die Datei wurde nicht ausgecheckt. Einziges Remote ist `origin` mit der erwarteten HTTPS-Adresse für Fetch und Push und einer Fetch-Zuordnung für `main`. Keine lokalen Tags, kein Hook-Verzeichnis und keine Treffer bei den geprüften Konfigurationsschlüsseln.

**Unabhängiger GitHub-Abgleich.** ID 1490523290 gehört weiterhin zum öffentlichen Testrepo `Sunshinerene/Sunny-S1-Protection-Test`. Adresse und Commit stimmen mit dem Prüfblock überein. Einzige Ref ist `refs/heads/main` auf `7b2a07948a55ff0f692a50e0da59582b723c79d3` mit ausschließlich `README.md`. Keine offenen PRs, Releases oder Actions-Läufe. Regelwerke 30459237 und 30464408 unverändert deaktiviert, ohne Bypass-Einträge. Beide produktiven Regelwerke unverändert deaktiviert. Die vier [Vergleichswerte aus ANDROID-09](#android-09) im Entwicklungsrepo stimmen vor DOC-002 überein.

Die Prüfung der Push-Adresse erfolgte lokal. Es gab keinen Push. Schreib- und Löschrechte, Bypass im späteren Zugriffskontext und tatsächliche Schutzwirkung bleiben offen. Dieser Befund eröffnet den Vergleichszeitraum für E01/E02 noch nicht.
