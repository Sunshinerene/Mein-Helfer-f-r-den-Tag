# Projektregeln

- Chat 00 koordiniert alle Änderungen.
- Vor Änderungen aktuellen Quellcode und Branch prüfen.
- Parallel nur unabhängige Bereiche bearbeiten; keine gleichzeitigen Änderungen derselben Datei.
- Build und Tests abwarten, bevor abhängige Änderungen erfolgen.
- Qualität und Datensicherheit vor Geschwindigkeit.
- Nach wichtigen Schritten Status, Log, Entscheidungen und Tests aktualisieren.
- Öffentliches Repository: keine personenbezogenen Daten, Pflegeunterlagen, Zugangsdaten, Schlüssel oder privaten Chatprotokolle dokumentieren.
- Ungeprüfte Angaben ausdrücklich kennzeichnen.

## Verbindliche Entwicklungsroutine

1. Koordination: Chat 00 legt den nächsten Arbeitsschritt fest.
2. Bestandsprüfung: aktuellen Quellcode, Branch, Status und Abhängigkeiten prüfen; bei Wiederaufnahme zuerst das Projektgedächtnis lesen.
3. Fachbereich: Aufgabe zuordnen und Änderungen umsetzen.
4. Build: Änderungen in GitHub sichern, passenden Build ausführen (APK bei Android-Änderungen, eigenständige JVM-Tests bei reinen Core-Änderungen) und Ergebnis abwarten.
5. Funktionstest: neue und betroffene bestehende Funktionen prüfen; getestete Funktionen erhalten.
6. Fehlerbehebung: bei Fehlern Ursache analysieren, korrigieren und zu Build und Test zurückkehren. Keine abhängigen Änderungen bei fehlgeschlagenen Builds.
7. Projektgedächtnis: Status, Log, Entscheidungen, Testergebnisse und offene Aufgaben aktualisieren.
8. Meilenstein: nach erfolgreichen Tests Entwicklungsstand freigeben und gegebenenfalls Versions-Tag setzen.
9. Nächster Schritt: abhängige Entwicklung erst nach Abschluss beginnen.

## Chatorganisation

Projektchats fortlaufend zweistellig nummerieren und in CHAT_INDEX.md dokumentieren. Chats 00 bis 14 sind laut Nutzer am 26.11.2026 im Projekt vorhanden; nächste Nummer: 15.

Qualität, Stabilität und Datensicherheit haben Vorrang vor Geschwindigkeit.

## Parallele Entwicklung
AGENTS.md und FILE_OWNERSHIP.md beachten. Work vorerst nicht einsetzen; Codex-Aufträge klein halten und tatsächlichen Verbrauch nach erstem Auftrag erfassen. Keine Implementierung ohne konkretes GO. Gemeinsame Dateien nur nach Koordination.

## KI-Einsatz und kontinuierliche Qualitätskontrolle (26.11.2026)
- Standard für reguläre Codex-Entwicklung: GPT-6.2 Sol, Denkaufwand Mittel, sofern verfügbar. Gering für einfache Änderungen/Dokumentation; Hoch für komplexe Architektur und Fehleranalyse; höchste verfügbare Stufe gezielt für kritische Sicherheitsprüfungen. Modellwahl je Auftrag begründen; keine starre Vorgabe.
- Nach jeweils drei abgenommenen Arbeitspaketen sowie bei kritischen Fehlern Qualitätscheck: Anforderungen, Codequalität, Testabdeckung, Nacharbeiten, Dauer, beobachteter Limitverbrauch und Wirksamkeit der Regeln. Änderungen gemeinsam freigeben und dokumentieren. Unbekannten Verbrauch nicht schätzen oder als gemessen ausgeben.
- Codex-Testergebnisse durch unabhängige CI und Review absichern. Keine Freigabe allein aufgrund eines Agentenberichts. Work bleibt vorerst Reserve.


## SUNNY-RULE-DOC-002 – Dokumentationsausnahme (09.12.2026)
Verbindlich durch die Projektleitung in Chat 00/2 genehmigt. Reguläre Dokumentationscommits zur Aktualisierung des Projektgedächtnisses sind im Rahmen eines genehmigten Arbeitspakets grundsätzlich erlaubt, auch wenn sonstige Ref-Änderungen ausgeschlossen sind. Die Ausnahme gilt ausschließlich für notwendige Dokumentationsdateien im zugewiesenen, genehmigten Branch und dessen normale Fast-forward-Fortschreibung durch einen Dokumentationscommit. Vorher aktuellen HEAD, Zuständigkeit, Dateiumfang, Workflow-Auslöser und wirksame Schutzregeln prüfen; bei Konflikt oder unerwarteter Außenwirkung stoppen. Nachher Diff und Commit nachvollziehbar kontrollieren. Kein Schreibrecht außerhalb der genehmigten Aufgabe.
Nicht umfasst: Programmcode, Build- oder Workflow-Dateien, Sicherheitseinstellungen, Anlage/Löschung von Branches oder Tags, Verschieben von Tags, Force-Push, Reset, nicht genehmigte Zusammenführungen, Signierung, Installation, Veröffentlichung, Sicherheits-FIX oder Umgehung technischer Schutzregeln. Ein ausdrücklich ausgesprochenes Schreibverbot (z. B. rein lesender Zugriff ohne Dokumentationscommit) hat weiterhin Vorrang; im Zweifel extern dokumentieren und gesonderte Freigabe einholen. Die Ausnahme ändert weder SUNNY-RULE-DOC-001 noch die sonstigen Freigabe- und Abnahmeregeln. Keine automatische fachliche Abnahme oder Ausführungsfreigabe.
