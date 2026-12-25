# MH04-C0 / D – Entscheidungs- und Gerätetestvorbereitung
01.12.2026 | Chat 00/2 | Owner GO: konzeptionelle Fortführung und Testvorbereitung, keine technische Ausführung.
Referenzen: CODEX-MH04-C-PREPARATION.md, CODEX-MH04-B1-PREPARATION.md, CODEX-MH04-A-REPORT.md; A integriert bei 5a499f645553ba1f9050220cfca37cf4ed41093e, beide Zielbranch-CI erfolgreich. Historische C-Angabe „A not integrated“ ist damit überholt. Keine Freigabe für B1/C1/D-Ausführung.

## C0 – Entscheidungspaket (Vorschläge, nicht beschlossen)
| Entscheidung | Vorschlag / zwingender Nachweis |
| --- | --- |
| C01 Kanäle/Identitäten | DEV de.meinhelfer.tag/dev, Stable de.meinhelfer.tag.stable/stable, Lab de.meinhelfer.tag.lab/disabled. Keine Laufzeitwahl des Kanals. Sunny getrennt. |
| C02 Schlüssel | Getrennte DEV/Stable APK-Schlüssel und davon unabhängige Metadaten-Vertrauensanker je Kanal. Lab optional eigener Testschlüssel erst nach GO. Keine Schlüssel erzeugen oder lesen. Legacy DEV-Testschlüssel ist kein Vertrauensanker. |
| C03 DEV-Migration | Vor Entscheidung installierten Paketnamen, versionCode, öffentliche Zertifikatsfingerabdrücke und Backup-Fähigkeit erfassen. Android-Kompatibilität/Lineage mit synthetischen Testgeräten nachweisen; bei abweichendem Signer kein In-place-Update unterstellen. Kein Uninstall/Restore echter Daten; G07/G01 koordinieren. |
| C04 Metadaten | JCS (RFC 8785) als erster zu prüfender Kandidat, strikt schema-validiert, Signaturalgorithmus Ed25519 oder ECDSA P-256 nach API26+-Interoperabilitätsprüfung und veröffentlichten Testvektoren entscheiden. Kein eigenes Kryptoverfahren. Vollständige Feldbindung gemäß C-PREPARATION, unveränderlicher Kandidat. |
| C05 Revision/Zeit | Persistente atomare Revision+Digest pro Kanal, gleichrevidiert nur gleicher Digest; unklare Zeit, Widerruf, Downgrade, Restore alter Zustände fail closed für Updates, nicht für lokale App-Nutzung. Offline-Grace und Recovery gemeinsam mit G07 entscheiden. |
| C06 Schutz | Normale CI weiterhin strikt unsigniert/JUnit only. Separat genehmigte manuelle Build-, Signing-, Metadaten- und Veröffentlichungsstufen mit exaktem Source-SHA, minimalen Rechten, geschützter Umgebung und unabhängigen Gates. Reale Environment-Settings, Branch-Schutz, Reviewer, Bypass und Artefaktzugriff vor C1 prüfen; nicht als bestätigt annehmen. |
| C07 Alt-Workflow | build-apk.yml kann bei main push bzw. manuellem Dispatch veröffentlichen/signieren. Vor Verteilung separate Migration/Freigabe, alte Clients/Feeds schützen; keine Änderung jetzt. |
| C08 Netz/Verteilung | HTTPS mit expliziter Origin-/Redirect-Hop-Policy, Größenlimits, vertrauenswürdige Metadaten vor Download, Digest/APK-Identität vor Installer. Restriktive Staging-Zugriffe und Asset-ID-Zuordnung nachweisen. G08/4-5, B2 und G07 abstimmen. |

C0-Abnahme erst nach dokumentierten Entscheidungen und Rückmeldungen der zuständigen Fachbereiche; keine Zustimmung unterstellen. C1 darf erst nach gesondertem GO isolierte unsignierte synthetische Workflow-/Provenienztests entwickeln, keine produktiven Signatur-/Releasepfade. B1 weiterhin gesperrt bis C-Vertrag und 4/5-Koordination; keine Updater-Umschaltung. Keine Secrets oder echten Pflegedaten.

## D – geplanter synthetischer Gerätetest
Voraussetzungen: separate Genehmigung geeigneter signierter Test-APK-Bereitstellung und Installation, genaue Artefakt-/SHA-/Signer-/Paket-/Versionsprüfung, synthetisches Android-Testprofil oder separates Gerät; keine produktive Stable-Verteilung. Vorhandene Installationen, Backup und Daten unverändert lassen. Prüfling und Android-Version dokumentieren. Unsignierte CI-APKs sind nicht direkt installierbar.

| ID | Test | Erwartung |
| --- | --- | --- |
| D01 | Identitäten und drei Launcher prüfen | DEV/Stable/Lab getrennt, erwartete Labels/Icons und jeweils korrekter Start; Sunny unverändert. |
| D02 | DEV und Stable mit unterschiedlichen synthetischen Aufgaben/Terminen/Dokumenten/Medikamenten befüllen | Kein wechselseitiges Lesen, Anzeigen oder Ändern; getrennte lokale Zustände nach Neustart. |
| D03 | Teilen-Dialog, Widgets und FileProvider mit synthetischer Datei | Richtige Zielapp; URI-Zugriff nur explizit erlaubt, keine kanalübergreifende unbeabsichtigte Freigabe. |
| D04 | Lab starten und synthetische Diagnose durchführen | Kein Zugriff auf produktive Funktionen/Daten, kein Updater; produktive Apps unverändert. |
| D05 | DEV-Update bei nachgewiesen kompatiblem Signer und erlaubter Version | In-place ohne Deinstallation; synthetische Daten, Einstellungen und Erinnerungen bleiben erhalten. Bei inkompatiblem Signer STOP statt Erzwingen. |
| D06 | Stable-Neuinstallation im isolierten Profil | Leerer Ausgangszustand; keine automatische Übernahme von DEV. Keine echte Migration/Restore. |
| D07 | Neustart, Flugmodus, Start und Bedienung | Offline-Kernfunktionen und getrennte Zustände weiterhin nutzbar; keine Netzpflicht. |
| D08 | Berechtigungen und Hintergrundfunktionen | Keine neuen Rechte außerhalb geprüfter Variante; Erinnerungen und Widget dem richtigen Paket zugeordnet. |
| D09 | Abbruch/Fehler eines Testablaufs | Kein Datenverlust in anderer App; keine ungeplante Installation, Wiederherstellung oder Veröffentlichung. |
| D10 | Abschlussvergleich | Sunny Brain und bestehende App außerhalb des Testprofils unverändert; Testdaten bleiben synthetisch. |

Nachweise je Fall: PASS/FAIL/BLOCKED, Geräte-/OS-Daten, geprüfter APK-Hash, öffentlicher Signer-Fingerprint, Vorher/Nachher-Soll/Ist ohne sensible Daten, Fehler und Reproduktionsschritte. Kein Test als bestanden werten ohne tatsächliche Durchführung. Bei Datenleck, unerwartetem Installer, falschem Paket/Signer oder Abweichung STOP. Keine eigenständige Datenlöschung oder Deinstallation. Backup/Restore- und Update-Vertrauensprüfung über G07/G01/B1/B2 separat freigeben; erst danach produktive Abnahme erwägen.

## Nächste Freigabe
C0 lesende Bestandsaufnahme (Workflow-, Schutz- und Berechtigungsmetadaten soweit verfügbar, keine Secrets), Entscheidungsabgleich mit Fachbereichen und konkretisierter C-Vertrag; D-Matrix fachlich prüfen und Testumgebung planen. Keine Signierung, Installation, Veröffentlichung, Sicherheits-FIX, Workflow- oder App-Code-Änderung.
