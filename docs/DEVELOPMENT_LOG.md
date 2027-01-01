# Entwicklungslog

## 26.11.2026
Projektgedächtnis beschlossen. Dokumentation getrennt vom App-Code angelegt.

Neue Einträge: Datum, Bereich, Commit/PR, Änderung, Ergebnis, offene Punkte und nächster Schritt.

## 26.11.2026 – Codex-Vorbereitung
AGENTS.md, SUNNY_ARCHITECTURE.md, FILE_OWNERSHIP.md, CODEX_WORKPACKAGES.md im Dokumentationsbranch angelegt. Keine App-Codeänderungen. Nächster Schritt: 6A-Vertrag und Build-Scope prüfen, Dokumentationsreview, Freigabe.

## 26.11.2026 – Core Foundation v0.1
Codex-Commit eeea22f; QA-Regeln 488e632; CI 933208e, Push-Trigger 67138b2, Workflow-Abgleich 3ca5748. Unabhängiger Run 45890435686 erfolgreich. Nutzer-GO, PR #7 Merge c19560a. Keine Android-Dateien verändert. Nächster Schritt: Post-Merge-CI und 6B Runtime-Vertrag.


## 2026-11-27 – CODEX-6B.1 accepted
Owner GO in Chat 00; PR #8 merged into entwicklung/sunny-2 at 3b20278e408741f2ec18c908a0c42c9c92160956, reviewed head 00d1f0154fb87dd7a9a8a84c225c31adb8d62201. Independent CI run 45900020601: 131 tests, zero failures/errors/skips; build 42s. Three files exclusively sunny-core; 110 baseline tests unchanged, 21 new synthetic tests. No Android changes. Post-merge CI pending. 6B.2 must enforce shared exclusive model access including import/delete, quarantine backend after uncertain cleanup, and verify cooperative cancellation; 6B.3 real device evidence required. No native runtime/device acceptance yet. Steps 4/5 remain open. Next 6B.2 scope requires separate approval.

## 24.12.2026 – S1.5a-LOCAL-ANDROID-07 und -08

Die Projektleitung hat die Repository-Auswahl des Codex Connectors gespeichert und nach unabhängiger Kontrolle die Bestandsaufnahme abgenommen. 00/3 ist als aktive Zentrale abgeglichen. Der Schutztestplan enthält die noch offenen Nachweise und die nächsten getrennten Freigaben.

DOC-002 auf `entwicklung/sunny-2`, Ausgangscommit `bd640dce32c9e3dfba0381c448fe66cffe527ea6`. Die acht Workflow-Dateien enthalten keinen zu dieser reinen Dokumentationsänderung passenden automatischen Auslöser. Kein offener PR auf diesen Zielbranch bearbeitet die fünf betroffenen Dateien. Kein Build oder Schutztest im Auftrag. S1.5b bleibt gesperrt.

## 24.12.2026 – ANDROID-08, Abgleich nach der Formularprüfung

Die abweichenden Häkchen im Branch-Entwurf wurden vor der letzten Sichtprüfung korrigiert. Bei der anschließenden GitHub-Abfrage fiel eine vorzeitige Speicherung auf. Die Projektzentrale hat den Bestand erneut gelesen und die Abweichung dokumentiert. Keine Änderung der Regelwerke durch die Projektzentrale. Nächster Schritt ist die Entscheidung über den deaktivierten Bestand.

## 25.12.2026 – S1.5a-LOCAL-ANDROID-09

00/3 hat die Sichtprüfung von ANDROID-08 abgeschlossen. Die erneute lesende Prüfung bestätigt die bestehende deaktivierte Branchregel. Die Projektzentrale hat den Bestand für spätere Vergleiche erfasst und die Kontrolle vor und nach einer möglichen Tag-Speicherung geplant.

DOC-002 auf `entwicklung/sunny-2` ab `cc96de92119c9ccfed884c9eade543c9e924e11e`. Keine Überschneidung der fünf Dokumentationspfade mit offenen PRs auf diesem Zielbranch. Die acht Workflow-Dateien enthalten für diesen Dokumentationscommit keinen passenden Auslöser. Testrepo und Einstellungen blieben unangetastet.

## 25.12.2026 – ANDROID-09, Ergebnis der Gegenprüfung

Die Projektzentrale hat die administrativen Ansichten des Testrepos mit der Bestandsaufnahme abgeglichen. Der Tag-Regelsatz ist weiterhin ungespeichert. Die Entscheidung über den nächsten Schritt liegt bei der Projektleitung.

DOC-002 ab `eb49b034f85d78252fe75c169416f18cc02dd570` auf `entwicklung/sunny-2`. Die vier Dokumentationsdateien überschneiden sich mit keinem offenen PR auf diesem Zielbranch. Kein passender automatischer Auslöser in den acht Workflows. Keine Änderungen im Testrepo.

## 25.12.2026 – ANDROID-10, Nachkontrolle

Die Projektleitung hat die GitHub-Bestätigung und die Übersicht beider Regelwerke vorgelegt. Die Projektzentrale hat die gespeicherte Konfiguration über die API mit dem freigegebenen Entwurf verglichen. Die Übersicht zeigt für beide Regeln null passende Ziele. Die drei Testnamen sind konfiguriert, die zugehörigen Git-Referenzen existieren noch nicht.

DOC-002 auf `entwicklung/sunny-2` ab `4132f28c83e9a3b6ddf6280bc93a340f8d965b87`. Keine Überschneidungen der vier Dokumentationsdateien mit offenen PRs auf diesem Zielbranch. Für diesen Dokumentationscommit ist in den acht Workflows kein passender automatischer Auslöser vorhanden. Keine Änderung der Testkonfiguration durch die Projektzentrale.

## 25.12.2026 – ANDROID-11, Ausführungsplanung

00/3 hat ANDROID-10 abgenommen. Akteur und Rollen eingeordnet, die zwölf Fälle aus S1.3 mit ANDROID-06 abgeglichen und die Bedingungen für Abbruch und Bereinigung konkretisiert. GitHub-Daten lesend überprüft. Keine Anmeldung auf dem Gerät, keine Änderung im Testrepo und keine Testausführung.

DOC-002 auf `entwicklung/sunny-2` ab `53563d9c93483c8c9d21c4057dfc18386b85b330`. Fünf Dokumentationsdateien im Zuständigkeitsbereich der Projektzentrale. Keine Überschneidung mit den sieben offenen PRs auf diesem Zielbranch. Kein passender automatischer Auslöser in den acht Workflows. Branchschutz laut Branchabfrage aus, beide produktiven Regelwerke deaktiviert. Kein Build vorgesehen.

## 25.12.2026 – ANDROID-12, Vorbereitung

00/3 hat die Abnahme von ANDROID-11 und die Freigabe zur lokalen Vorprüfung festgehalten. Der Prüfblock wurde außerhalb des Geräts in temporären, synthetischen Benutzerverzeichnissen geprüft. Keine Ausführung im Testrepo. Kein Build.

DOC-002 auf `entwicklung/sunny-2` ab `cc44b6c2cd3da7ce83547b6fe01f03c1151c93d3`. Die fünf Dokumentationsdateien überschneiden sich mit keinem der sieben offenen PRs auf diesem Zielbranch. Kein passender automatischer Auslöser in den acht Workflows. Der Branchdatensatz meldet keinen aktiven Schutz. Beide produktiven Regelwerke sind deaktiviert.

## 25.12.2026 – ANDROID-12, Auswertung der Geräterückmeldung

00/3 hat die Ergebniszeile der vorgelegten Termux-Ausgabe ausgewertet und den GitHub-Stand erneut lesend verglichen. Keine Übernahme des Terminalverlaufs oder Bildes ins Repository. Der Gerätebefund schließt die lokale Vorprüfung ab. Keine Ausführung im Testrepo.

DOC-002 auf `entwicklung/sunny-2` ab `d407354406386fa87746950dd445bc2c09c66058`. Vier Dokumentationsdateien ohne Überschneidung mit den sieben offenen PRs auf diesem Zielbranch. Die acht Workflow-Dateien sind unverändert und enthalten keinen passenden automatischen Auslöser. Branchschutz laut Branchabfrage aus, beide produktiven Regelwerke deaktiviert. Kein Build vorgesehen.

## 25.12.2026 – ANDROID-13, Vorbereitung des anonymen Klons

Die Projektzentrale hat das öffentliche Testrepo anhand der ID und der vollständigen Commit-ID geprüft. Den Termux-Ablauf mit einem lokalen synthetischen HTTPS-Repository erprobt. Kein Zugriff auf das Gerät. Keine Änderung im Testrepo.

DOC-002 auf `entwicklung/sunny-2` ab `8ce0aa7edc982c741f17bdd6e0e7fb81d3e18ada`. Die fünf Dokumentationsdateien überschneiden sich mit keinem der sieben offenen PRs auf diesem Zielbranch. Kein passender automatischer Auslöser in den acht unveränderten Workflows. Branchdatensatz ohne aktiven Schutz, beide produktiven Regelwerke deaktiviert. Kein Build vorgesehen.

## 25.12.2026 – ANDROID-13, Nachkontrolle

00/3 hat die Ergebniszeile der Termux-Ausgabe ausgewertet und den GitHub-Stand erneut lesend geprüft. Kein Screenshot oder Terminalverlauf im Repository. Keine Änderungen im Testrepo.

DOC-002 auf `entwicklung/sunny-2` ab `5ffce0f8035c5ce304ab1447a6c43e04c5a732c6`. Die vier Dokumentationsdateien überschneiden sich mit keinem der sieben offenen PRs auf diesem Zielbranch. Kein passender automatischer Auslöser in den acht unveränderten Workflows. Branchdatensatz ohne aktiven Schutz, beide produktiven Regelwerke deaktiviert. Kein Build vorgesehen.
