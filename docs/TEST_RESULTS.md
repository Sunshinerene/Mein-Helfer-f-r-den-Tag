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
