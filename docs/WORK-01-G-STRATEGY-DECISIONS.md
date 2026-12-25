# WORK-01-G – Genehmigte Sicherheitsbeschlüsse
29.11.2026 – Projektzentrale 00/1
Grundlage: WORK-01-G_Sicherheitsstudie.pdf (17 Seiten) und WORK-01-G_Codex-Arbeitspakete.md, Chat 19, Studienbasis Integration 52447c2a27e79c076b4e3fa9553418eb67b0e4c6, Sicherheitsbranch 3518f249acfb8e156339fd72aa599a8415402a60, Brain 2a8abac05dc38b16130d915a16f837eac02f47f1. Originaldateien bleiben in der Bibliothek; keine öffentliche Vollübernahme. Statische Befunde, keine neuen Gerätebeobachtungen, keine nachgewiesenen realen Vorfälle oder Rechtszertifizierung.
## Zehn genehmigte Beschlüsse
1. WORK-01-G als verbindliche Sicherheitsplanungsgrundlage aufnehmen.
2. G01–G03 als kritische Quellcodebefunde dokumentieren.
3. CODEX-G01 im bestehenden Sicherheitsstrang 4/5 vorbereiten.
4. CODEX-G02 als eigenständigen KI-Sicherheitsprüfauftrag vorbereiten.
5. CODEX-G03 als Dokumentimport-Prüfauftrag vorbereiten.
6. G04 als verbindliche zukünftige Guard-Anforderung aufnehmen.
7. G05–G10 in die Sicherheitsroadmap übernehmen.
8. Bestehende Backup- und Recovery-Schutzmaßnahmen erhalten.
9. Alle Beschlüsse im Projektgedächtnis dokumentieren.
10. Sunny Brain v0.4.2 weiterhin priorisieren.
## Befunde und Prüfaufträge (Vorbereitung, keine Ausführung)
G01 P0: DbCrypto/AppDatabase Klartext-Rückfall unter Fehlerbedingungen, keine belegte Entschlüsselung bestehender verschlüsselter Daten. Ziel entwicklung/backup-security, codex/work01g-g01-pruefung; ausschließlich neue docs/work-01-g/G01-PRUEFBERICHT.md und tools/work01g/g01/test_contract.py; >=6 Quellvertragsfälle. Schritte 4/5 koordinieren, vorhandene Nachweise nutzen. Ziel später fail-closed Room-freie Recovery mit Originaldaten/Schlüssel/Sidecars erhalten; kein stiller Ersatzbestand.
G02 P0: angezeigter und tatsächlicher KI-Empfänger können abweichen (Task-Provider/Fallback), Vorschau erfasst nicht alle Payloadteile, MedOverview Share auch bei KI-Aus mit manueller Auswahl; Cache-Kontext und Bilddaten berücksichtigen. Kein realer Versand nachgewiesen. Ziel entwicklung/sunny-2, codex/work01g-g02-pruefung; ausschließlich neue docs/work-01-g/G02-PRUEFBERICHT.md und tools/work01g/g02/test_contract.py; >=8 Quellvertragsfälle. Später Empfänger/Zweck/Nutzlast/Widerruf am Wirkungspunkt binden; neuer Anbieter neue Freigabe.
G03 P0: DocumentStore-Dateicommit vor DAO, MainViewModel.addDocumentNow liest aktive Person beim Insert, fehlende Kompensation im Catch. Kein tatsächlich falsch gespeichertes Dokument nachgewiesen. Ziel entwicklung/sunny-2, codex/work01g-g03-pruefung; ausschließlich neue docs/work-01-g/G03-PRUEFBERICHT.md und tools/work01g/g03/test_contract.py; >=6 Quellvertragsfälle. Später Entwurfsprofil binden, wiederaufnehmbarer Commit, kein Löschen fremder Dateien.
Originalaufträge vollständig vor Start lesen; aktuelle HEADs, AGENTS, FILE_OWNERSHIP, offene PRs, Baseline und Konflikte prüfen. Python-Standardbibliothek lesend gegen tatsächliche Quellen, --junit DATEI, separate benannte Fälle, negative Kontrollen gegen bloße Texttreffer; ehrliche XML-Zählung, Istbefund nicht mit Produktabnahme verwechseln. Keine App-/Core-/Build-/Workflow-Änderung, Geräte, echte Daten, Netzempfänger, Signierung, Merge. Draft PR gegen jeweiligen Zielbranch. Separate Ausführungs- und spätere Fixfreigabe. MH01/02/03 und Brain bleiben getrennt.
## Verbindliche künftige Guard-Anforderung
G04: Profil, Aktion, Empfänger, Zweck, konkrete Nutzlast, Revision, Gültigkeit und Widerruf unmittelbar am tatsächlichen Wirkungspunkt prüfen; atomare Host-Autorisierung außerhalb des Modells. Vorhandener Mailentwurf-Guard mit Gerätefreigabe erhalten; keine produktive beliebige Modellaktion nachgewiesen. Registry-Metadaten keine produktiven Rechte. Fehlende Hostabdeckung vor sensiblen Aktionen schließen.
## Sicherheitsroadmap
G05 Speicher-/Cache-/Löschinventar; G06 Widget/Benachrichtigung/Sperre/TTS; G07 Backup/Restore/Reset/Recovery, Restfragen Staging/Platzmangel/Teilzustand; G08 Netzwerkgrenzen, Redirects, Paket/Signer/Version/Digest vor Installer; G09 MedCheck-Eingabefingerabdruck inklusive Menge/Alter und Freigabe, Altantwort datieren; G10 tatsächliche Datenflüsse, Zweck, Einwilligung, Widerruf und Aufbewahrung verständlich dokumentieren. Inventar vor Aussagen, Wirkungspunkt vor Widerrufstests. Prioritäten P1 aus Studie, bei neuen Nachweisen neu bewerten. Fachliche/rechtliche Bewertung offen. Authentisierten Archivabschluss, Rollback-Metadaten, Recovery-Sperre, Teilbackup-Kennzeichnung und Altbestandsschutz beibehalten. Keine echte Pflegeinformation in Prüfungen. Brain-Geräteabnahme höchste technische Priorität.
