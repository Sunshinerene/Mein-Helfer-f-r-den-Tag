# CODEX-7A.1 · Ergebnisbericht zur Sunny Registry Foundation

Die Registry verwaltet synthetische Modulmanifeste und versionierte Capability-Metadaten im Speicher einer JVM. Sie bindet Registrierung und Aktivierung an eine separate Host-Fixture und prüft Abhängigkeiten, Kompatibilität, Rechte und die aktuelle Revision. Im lokalen Core-Lauf bestanden alle **208 Tests**, darunter **160 unveränderte Baseline-Tests** und **48 neue Registry-Testmethoden**. Die Zuordnung unten beschreibt den nachgewiesenen Umfang von 7A.1 und die offenen Teilprüfungen aus 7A.

## Basis und Arbeitsumfang

- Die Ausführungsfreigabe in [PROJECT_STATUS.md](PROJECT_STATUS.md) lag bei `5eea3f877026c2dcdc44612776607ef9797dd2f4` vor. Diese SHA war bei Arbeitsbeginn der verifizierte HEAD von `entwicklung/sunny-2` und ist die Basis von `codex/sunny-registry-foundation`.
- Der geprüfte Quellcommit ist `303b084467a50f9b606850ca64c062a7f71d198e`. Der Zielbranch war bei der Prüfung vor dem Draft-PR bei `3b23c390ed8cfd697d9af386e4a6b2bc165324af`. Seine zwei zusätzlichen Commits betrafen ausschließlich den Projektstatus und den WORK-01-Auftrag, ohne Überschneidung mit den Registry-Pfaden oder Änderungen an Core und Workflows.
- Maßgeblich sind [der Arbeitsauftrag](CODEX-7A1-REGISTRY-FOUNDATION.md) und [der akzeptierte 7A-Entwurf](CODEX-7A-REGISTRY-DESIGN.md). [Die 7X-Studie](CODEX-7X-MODULE-FEASIBILITY-REPORT.md) diente als Planungshintergrund für die Trennung von Vorschlag, Vertrauensnachweis und Host-Freigabe.
- Der Diff umfasst vier neue Dateien. `RegistryModel.kt` und `ModuleRegistry.kt` liegen unter `sunny-core/src/main/kotlin/de/meinhelfer/sunny/core/registry/`, `ModuleRegistryTest.kt` im entsprechenden Testpfad und dieser Bericht unter `docs/`. Der Scope-Abgleich erfasst auch App-, Brain-, Launcher-, Workflow- und Build-Pfade.

## Technischer Vertrag dieses Inkrements

1. **Registrierung.** Die Registry prüft Struktur und Feldgrenzen, bevor sie einen Eintrag übernimmt. Die Host-Fixture bindet den vollständigen typisierten Deskriptor einschließlich Herkunft, Modul-ID und Version an einen opaken Digest sowie an statische Adapter-IDs. Ein wiederholt eingereichter identischer und weiterhin vertrauenswürdiger Eintrag ist idempotent. Ein anderer Digest zur gleichen Modulversion führt zu einem Versionskonflikt. Neue Einträge beginnen inaktiv.
2. **Planung und Aktivierung.** Ein Plan gilt für genau eine Registry-Instanz, Revision und Zielversion. Die Planung prüft Host-, Connect- und Core-Version, den vorgeschlagenen aktiven Graphen, Capability-Kollisionen, Adapter-IDs und verfügbare Pflichtrechte. Bei einer noch unbesetzten Abhängigkeit durchsucht die Zyklenerkennung alle registrierten, weiterhin vertrauenswürdigen und versionspassenden Kandidaten. Ein dabei gefundener Zyklus wird konservativ als Hindernis gemeldet. Die Registry wählt keine Ersatzversion und aktiviert keine Abhängigkeit automatisch. Die Aktivierung prüft den Plan und die fachlichen Voraussetzungen erneut und verlangt eine ausdrückliche Rechteauswahl für die Zielversion.
3. **Entzug und Deaktivierung.** Reguläre Deaktivierung setzt den Eintrag auf inaktiv und verwirft seine aktiven Rechte. Aktive Abhängige verhindern die reguläre Deaktivierung. Vertrauensentzug, Verlust eines Pflichtrechts oder Host-Inkompatibilität sperren die betroffenen aktiven Module samt aktiven Abhängigen und entfernen ihre Capabilities in derselben Revision. Eine Änderung der Rechteverfügbarkeit kann bestehende Freigaben reduzieren. Wiederhergestellte Rechte erfordern eine neue ausdrückliche Aktivierung, bei einem noch aktiven Modul nach regulärer Deaktivierung. Der Entzug eines optionalen Rechts wirkt auf die betreffenden Capabilities, während andere Auflösungen zulässig bleiben.
4. **Versionswechsel und Rollback.** Pro Modul-ID gibt es höchstens eine aktive Version. Ein erfolgreicher Wechsel tauscht Status, Rechte und Capability-Index unter derselben Sperre aus. Ein abgelehnter Wechsel behält den bisherigen Snapshot bei. Der Rollback-Plan verwendet die zuletzt im aktiven Zustand abgelöste Version und prüft sie mit den aktuellen Voraussetzungen. Reguläre Deaktivierung löscht diese Rücksprungreferenz. Der Rückweg ist eine neue Transaktion mit aktueller Rechteauswahl.
5. **Auflösung und atomarer Zustand.** Mutation, Planung und Auflösung vergleichen eine vom Fixture-Host gehaltene Objektidentität. Die Auflösung prüft aktuelle Revision, Capability-Version, beide Schema-IDs und die aktiv freigegebenen Capability-Rechte. Ihr Rückgabewert enthält ausschließlich Metadaten. Die Publikation ersetzt den Registry-Zustand in einem synchronisierten Schritt durch einen defensiv kopierten Snapshot. Betroffene Indizes sind an dieselbe Revision gebunden. Abweisungen liefern feste Fehlercodes und bei einem Zyklus einen Modulpfad.

## Ausgeführte Prüfungen

Java war Eclipse Temurin **17.0.17**, Gradle **8.11.1**, Kotlin JVM **2.2.21** und JUnit **4.13.2**. Die vorinstallierte Toolchain wurde per `source /workspace/.mein-helfer-android/activate.sh` aktiviert. Auf der unveränderten Basis und anschließend auf dem Quellcommit lief jeweils der vorgeschriebene Befehl.

```sh
gradle -p sunny-core --no-daemon --no-parallel --max-workers=2 clean test
```

| JUnit-XML aus `sunny-core/build/test-results/test/` | Tests | Fehlgeschlagen | Fehler | Übersprungen |
| --- | ---: | ---: | ---: | ---: |
| Basis vor Implementierung | 160 | 0 | 0 | 0 |
| Bestehende Tests im abschließenden Lauf | 160 | 0 | 0 | 0 |
| Neue Registry-Methoden im abschließenden Lauf | 48 | 0 | 0 | 0 |
| Abschließender Gesamtlauf | 208 | 0 | 0 | 0 |

Ein Python-Abgleich der XML-Dateien verglich die vollständige Multimenge aus JUnit-Klassen- und Testnamen auf Basis und Quellcommit. Alle 160 bestehenden Ausführungen sind erhalten. Die 48 neuen Testnamen sind eindeutig. Der Parallelitätstest synchronisiert zwei Threads mit CountDownLatch und prüft genau einen Schreibgewinner bei gleicher Planrevision, ohne Sleeps.

Ein zusätzlicher Offline-Lauf in der Standard-Sandbox scheiterte beim Start des Gradle-Daemons am lokalen Socket. Derselbe Offline-Testbefehl gelang mit erlaubter lokaler Prozesskommunikation. Der abschließende vorgeschriebene Lauf auf dem Quellcommit war erfolgreich. Die bestehende Gradle-Konfigurationsaufgabe `checkKotlinGradlePluginConfigurationErrors` meldet bei dieser Konfiguration `SKIPPED`. Die JUnit-Pflichtsuite hatte null übersprungene Testfälle.

`git diff --check` und `git diff --name-status` prüfen Whitespace und den zugelassenen Add-only-Dateiumfang. GitHub-CI und unabhängiges Review sind separate Nachweise. Die Tabelle enthält lokale Ausführungen.

## REG-01 bis REG-16

Alle aufgeführten Methoden stehen in `ModuleRegistryTest`. Die Spalte zu offenen Teilprüfungen nennt bewusst zurückgestellte Prüfungen aus 7A.

| Fall | Nachgewiesen mit | Offene Teilprüfung |
| --- | --- | --- |
| REG-01 | `registersBothHostExamplesInactive` registriert die synthetischen MeinHelfer- und DAW-Varianten in getrennten Host-Katalogen. Auflösung liefert für beide inaktiven Einträge keine Metadaten. | — |
| REG-02 | `rejectsUnknownManifestVersionBeforeTrust` und die typisierten Negativtests für Felder, Bereiche und Listen prüfen die semantische Validierung. | JSON-Eingabe, doppelte rohe JSON-Schlüssel, unbekannte JSON-Felder, Byte- und Größenlimits der serialisierten Form. |
| REG-03 | `registrationIsIdempotentForExactDescriptorAndDigest`, `rejectsConflictingDigestAtSameVersion` und `digestMustMatchEvenOnFirstRegistration` prüfen Identität, Konflikt und Digest-Bindung. | Kanonische Byte-Repräsentation und produktive Digest-Bildung oder -Prüfung. |
| REG-04 | `rejectsDuplicateCapabilityIds`, `rejectsCapabilitiesOutsideTheirNamespace`, `rejectsCollisionBetweenNestedActiveNamespaces`. | — |
| REG-05 | `hostUpperBoundRejectsWithoutChangingState`, `rejectsIncompatibleConnectIndependentlyOfHostApi`, `checksPlatformDependencyAgainstHostReportedCoreVersion` und `rangesCompareNumericallyWithExclusiveUpperBound`. | Reale Host- und Connect-Versionsermittlung. |
| REG-06 | `distinguishesMissingInactiveAndIncompatibleDependencies` prüft die drei Ursachen und die manuelle Aktivierungsreihenfolge. | — |
| REG-07 | `reportsCycleThroughInactiveCandidatesBeforeMissingDependency`, `reportsVersionMatchingSelfCycle`, `cycleDetectionIgnoresInactiveCandidatesOutsideVersionRange`. | — |
| REG-08 | `mandatoryRightsRequireBothEligibilityAndExplicitApproval` prüft fehlende Verfügbarkeit, fehlende ausdrückliche Auswahl und die spätere Metadatenauflösung. | Guard-Autorisierung und tatsächlicher Adapteraufruf. |
| REG-09 | `optionalRightDenialDoesNotBlockActivation`, `optionalRevocationGatesOnlyAffectedCapabilitiesAndCannotRestoreOldApproval`. | Ausführung am tatsächlichen DAW-Adapter und dortiges Deny-Verhalten. |
| REG-10 | `metadataResolutionRejectsWrongVersionAndSchemaIds` prüft die passende Metadatenanfrage und Abweisungen bei abweichender Version oder Schema-ID. | Authentifizierter Aufrufer, Zweck, Personenscope, Lebensdauer des Grants und tatsächlicher Adapteraufruf. |
| REG-11 | `unconfirmedProvenanceAndAlteredContentWithSameDigestAreRejected`, `missingStaticAdapterPreventsActivation`, `callerCannotSubstituteTheirOwnAdapterMapAfterConstruction`. | Reale Herkunftsnachweise, produktive Adapterbindung und Validierung von Nutzdaten gegen Eingabe- und Ausgabeschemata. |
| REG-12 | `revokedRightMakesPlanAndPriorResolutionStale`, `staleDeactivationAndPolicyWritesHaveNoEffect`, `concurrentPlansOfSameRevisionHaveExactlyOneWinner`. | Gemeinsame atomare Prüfung von Host/Guard unmittelbar bei realer Datenfreigabe oder Adapterwirkung. |
| REG-13 | `regularDeactivationRejectsActiveDependentsButRevocationBlocksTransitively`, `trustRevocationBlocksDependentsAndRestorationRequiresFreshApproval`, `incompatibleHostBlocksTransitivelyAndRecoveryDoesNotReactivate`. | — |
| REG-14 | `failedUpgradePreservesOldCapabilityAndSuccessfulUpgradePublishesOnce` und `upgradeChecksAlreadyActiveDependentsAgainstProposedVersion`. | Produktiver Adapterwechsel und Datenmigration. |
| REG-15 | `rollbackRevalidatesRevokedRightsAndRequiresFreshExplicitApproval`, `rollbackRechecksHostCompatibilityForPreviousVersion`, `rollbackRequiresAnActuallyDisplacedVersion`. | Rollback realer Hostwirkungen oder persistenter Daten. |
| REG-16 | `unauthenticatedProposalCannotRegisterActivateAlterPolicyOrResolve`, `rejectsForeignAndFabricatedPlansAtMatchingRevision` und Manipulationsversuche gegen den typisierten Deskriptor. | Review- und Freigabepipeline für Modellvorschläge, einschließlich Modell- und Workflow-Integration in späteren Paketen. |

## Grenzen und offene Entscheidungen

- **Vorläufige Obergrenzen.** Der statische Fixture-Katalog umfasst bis zu 128 Modulversionen pro Registry. Ein Manifest beschreibt bis zu 16 Abhängigkeiten, 32 Capabilities und 32 Rechte. Eine Capability referenziert bis zu 32 Rechte. IDs sind 1–96 ASCII-Zeichen lang und bestehen aus kleingeschriebenen alphanumerischen Segmenten. `sunny` und `sunny.*` sind für die Plattform reserviert. Quellreferenz und opaker Fixture-Digest verwenden bis zu 128 Zeichen aus einem begrenzten ASCII-Zeichensatz. Rechtezwecke sind auf 200 UTF-16-Codeeinheiten begrenzt. Versionen akzeptieren drei numerische Komponenten bis `Int.MAX_VALUE`, ohne Präfix, führende Nullen, Prerelease oder Build-Metadaten. Bereichsgrenzen sind unten inklusiv und oben exklusiv. Produktive Grenzen und fachliche Erweiterungen bleiben zu vereinbaren.
- **Vertrauensgrenze.** Die Fixtures und ein frisches Host-Identitätsobjekt kommen aus der vertrauenswürdigen JVM-Testumgebung. Die Schnittstelle nimmt typisierte Werte und gewöhnliche, beim Einlesen stabile Collections entgegen. Isolation gegen bösartigen Code im selben JVM-Prozess, Reflektion, unzuverlässige Collection-Implementierungen oder Zugriff auf das Host-Objekt liegt außerhalb des Vertrags. Der Fixture-Digest ist ein extern gesetzter Identifikator. Die Produktionsquelle der Vertrauensdaten, Signaturen, kanonische Serialisierung, Schlüsselrotation und Vertrauenswiderruf über Prozessgrenzen sind offen.
- **Rechte und Wirkung.** Die Rechte sind synthetische, pro Modulversion geführte Metadaten. Ihre Verfügbarkeit und die ausdrücklich für eine Aktivierung gewählte Menge sind getrennt. Entzogene aktive Rechte werden verworfen. Für produktive Nutzung braucht es einen Host-/Guard-Vertrag für Scope, Zweck, Laufzeit, Authentifizierung, Widerruf, Schemata und die Prüfung am tatsächlichen Wirkungspunkt. Bereits ausgegebene Metadaten können als Beschreibung veralten. Die Registry verarbeitet keine Nutzdaten und lädt oder startet keine Adapter.
- **Prozess und Aktualisierung.** Jede Registry ist auf eine feste synthetische Host-ID beschränkt. Katalog, Revisionen, aktive Freigaben und Rücksprungreferenzen leben ausschließlich im Prozess. Persistenz, Neustartverhalten, IPC, Verteilung, Installation, Deinstallation, Datenmigration, Netzwerk, Android-Integration und produktive Governance bleiben offenen Folgeentscheidungen vorbehalten. Die Registry ist an keine App, keinen Launcher und kein Modell angeschlossen.

## Rücknahme

Vor einer Integration genügt das Schließen des Draft-PR. Nach einer separat genehmigten Integration können Quell- und Berichtsänderungen zusammen per Revert zurückgenommen werden. Die Implementierung schreibt keinen dauerhaften Registry-Zustand, der eine Migration oder Wiederherstellung erfordert. Die Projektabnahme verbleibt bei Chat 00/1.
