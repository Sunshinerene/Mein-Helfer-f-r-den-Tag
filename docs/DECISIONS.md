# Entscheidungen

- Chat 00 koordiniert die Entwicklung.
- Test-App als Dev-Tool weiterführen.
- Projektgedächtnis in GitHub pflegen.
- Neue Projektchats fortlaufend nummerieren.

Entscheidungen mit Datum, Begründung und Auswirkungen ergänzen.

## 26.11.2026
Grundsätzliche Architektur und parallele Entwicklung durch Nutzer bestätigt. Sunny Core unabhängig von MeinHelfer; Guard außerhalb der Modellentscheidung. Schrittweise Modulstruktur. Einzelne technische Verträge und Arbeitspakete noch freizugeben. Dokumentationsbranch bleibt bis Review getrennt.

## 26.11.2026 – Qualität und Abnahme
KI-Denkaufwand risikobasiert, Qualitätscheck nach drei abgenommenen Paketen, unabhängige CI vor Freigabe (PROJECT_RULES.md). Nutzer genehmigt 6A-Integration nach 110/110 CI-Tests. Merge statt Squash zur Erhaltung der Commit-Historie. Core bleibt eigenständiger JVM-Build; Android-Anbindung separat. main bleibt unverändert.


## 2026-11-27 – CODEX-6B.1 accepted
Owner GO in Chat 00; PR #8 merged into entwicklung/sunny-2 at 3b20278e408741f2ec18c908a0c42c9c92160956, reviewed head 00d1f0154fb87dd7a9a8a84c225c31adb8d62201. Independent CI run 45900020601: 131 tests, zero failures/errors/skips; build 42s. Three files exclusively sunny-core; 110 baseline tests unchanged, 21 new synthetic tests. No Android changes. Post-merge CI pending. 6B.2 must enforce shared exclusive model access including import/delete, quarantine backend after uncertain cleanup, and verify cooperative cancellation; 6B.3 real device evidence required. No native runtime/device acceptance yet. Steps 4/5 remain open. Next 6B.2 scope requires separate approval.


## 09.12.2026 – SUNNY-RULE-DOC-002 (verbindlich)
Projektleitung genehmigt die Dokumentationsausnahme und nachträgliche Übernahme des S1.3-Testplans. Begründung: vollständiges Projektgedächtnis ohne Aufweichung technischer Freigabegrenzen. Nur notwendige reguläre Dokumentationscommits im genehmigten Branch, ausdrücklich ausgesprochenes Schreibverbot hat Vorrang. Vollständige Regel und Prüfgrenzen in PROJECT_RULES.md. S1.3 bleibt reine Planung, keine Aktivierung oder Testfreigabe; S1.4a separat.


## 09.12.2026 – S1.4b Testumgebung
Projektleitung bestätigt nach Sichtprüfung GitHub Free und genehmigt die Festlegung des separaten öffentlichen Repositories Sunshinerene/Sunny-S1-Protection-Test mit ausschließlich synthetischen Testdaten. Kein Fork, kein Import, keine produktiven Dateien/Historie/Schlüssel oder Workflows; kein Tarifupgrade. Begründung: öffentliche Rulesets sind im Free-Tarif verfügbar, private nicht. Entscheidung und Einrichtungsvorbereitung genehmigt; tatsächliche Anlage, Testregelwerke, Testausführung und Bereinigung bleiben separate Freigaben. Produktionsregelwerke unverändert deaktiviert.


## 10.12.2026 – S1.5a-CODEX Ausführungspräferenz und Restrisiko
Owner wählt Codex Cloud als bevorzugte Ausführungsumgebung und akzeptiert das dokumentierte Restrisiko des verbleibenden Codex Connectors ausschließlich für synthetische Tests unter den definierten Kontrollbedingungen. Separate Umgebung und rein lesender Fähigkeitsnachweis genehmigt. Keine Testausführung, Ref-Anlage, Pushes außerhalb genehmigter Dokumentation, Aktivierung oder Rechteerweiterung. Tatsächlicher Cloud-Zugriff und vollständiger Git-Ausführungs-/Bereinigungsweg noch offen. Weitere Schritte separat freizugeben.

## 24.12.2026 – ANDROID-07, Variante B

Die Projektleitung bestätigt die begrenzte Repository-Auswahl des ChatGPT Codex Connectors für vier Entwicklungsprojekte und das separate S1-Testrepo. Die Auswahl erhält die bisherigen Rechte in diesen fünf Projekten. Sie erteilt keinen Entwicklungsauftrag für andere Projekte. Der Connector bleibt als Integration bei der Isolationsprüfung zu berücksichtigen.

Die Abnahme gilt für die Bestandsaufnahme. ANDROID-08 umfasst die Planung der nächsten Prüfung. Für Speicherung und Aktivierung von Testregeln, Zugangsmittel, Testausführung und Bereinigung sind gesonderte Freigaben erforderlich. Die produktiven Regelwerke bleiben deaktiviert.

## 25.12.2026 – ANDROID-08 und Ausgangsstand für ANDROID-09

Die Projektleitung nimmt die Sichtprüfung beider Formulare ab. Das am 24.12. vorzeitig gespeicherte, deaktivierte Testregelwerk 30459237 bleibt bestehen. Für weitere Vergleiche gilt dieser dokumentierte Zustand. Die Entscheidung ändert die damalige Freigabegrenze nicht und enthält keine Aussage zur tatsächlichen Schutzwirkung.

Für ANDROID-09 sind die erneute Isolationsprüfung, die Vorbereitung der kontrollierten Tag-Speicherung und die zugehörige Dokumentation genehmigt. Die Tag-Speicherung selbst ist eine separate Entscheidung.

## 25.12.2026 – ANDROID-10, begrenzte Freigabe in 00/3

Nach Abnahme von ANDROID-09 darf genau ein deaktiviertes Tag-Regelwerk gemäß dem geprüften Entwurf im Testrepo gespeichert werden. Die bestehende Branchregel 30459237 bleibt unverändert. Bei einem bereits vorhandenen Tag-Regelwerk, unklarem Speicherausgang oder Abweichungen ausschließlich den Bestand prüfen und den Befund melden. Nach der Speicherung beide Regelwerke unabhängig abgleichen und gemäß DOC-002 dokumentieren.

Keine Aktivierung, keine tatsächlichen Tags, keine Zugangsmittel, Tests, Rücknahme oder Änderungen an produktiven Regelwerken.

## 25.12.2026 – ANDROID-10 abgenommen, ANDROID-11 zur Planung freigegeben

Die Projektleitung in 00/3 nimmt die nachgeprüfte Speicherung des deaktivierten Tag-Regelwerks 30464408 bei unveränderter Branchregel 30459237 ab. Die frühere Abweichung beim Speichern der Branchregel bleibt dokumentiert. Die Abnahme betrifft die Konfiguration. Die praktische Wirkung bleibt offen.

ANDROID-11 umfasst die Bewertung des Testakteurs und der Berechtigungen, die Reihenfolge von Aufbau und Aktivierung, die Prüfung von Abbruch und Bereinigung sowie die Bereitschaft der zwölf Fälle. Keine Freigabe für neue Zugangsmittel, Änderungen im Testrepo, Aktivierung, Testausführung oder Löschung. Die produktiven Regeln bleiben deaktiviert.

## 25.12.2026 – Freigabe der Termux-Vorprüfung in 00/3

Die Projektleitung nimmt ANDROID-11 als Planung für die zwölf Fälle ab. ANDROID-12 erlaubt die lesende Prüfung der lokalen Git-Einstellungen auf Umleitungen, zusätzliche Ziele, automatische Aktionen und Hinweise auf gespeicherte Anmeldungen ohne Auslesen von Geheimnissen. Die Eignung für den späteren isolierten Aufbau ist zu bewerten. Dokumentation gemäß DOC-002. Keine Zugangsmittel, Konfigurationsänderungen, Aktivierung, Testausführung oder Bereinigung genehmigt.

## 25.12.2026 – ANDROID-12 abgenommen und ANDROID-13 freigegeben

Die Projektleitung hat die lokale Vorprüfung abgenommen. Genehmigt sind der einmalige anonyme HTTPS-Klon des öffentlichen S1-Testrepos auf dem Android-Gerät nach dem Plan aus ANDROID-12 und die Prüfung von Stand, Zielen, lokalen Einstellungen und Hooks. Die Freigabe beschränkt sich auf das neue lokale Verzeichnis und die zugehörige Dokumentation gemäß DOC-002. Keine Token-Erstellung, Schreibvorgänge am Testrepo, Test-Commits, Regelaktivierung, Schutztests oder Löschungen.
