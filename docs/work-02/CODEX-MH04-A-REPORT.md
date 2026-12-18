# CODEX-MH04-A · App-Identitäten und Build-Konfiguration

Basis `6201580103f72c885b666575c38090d8302e2d61`, zugleich Ausführungsfreigabe. Der Arbeitsauftrag stammt aus `7a3bc0ddf6263d32ca197f0e30c321aa3abe71eb`. Der ausführbare Basisbaum entspricht dem in CI geprüften Stand `523aad3a058c13908d96e97cd285b1f76270fe9b`. Die offenen PRs zum Zielbranch hatten keine Pfadüberschneidung. Der Arbeitsbranch ist `codex/mh04-a-build-identities`, das PR-Ziel ist `entwicklung/sunny-2`. [Referenzlauf für die Baseline](https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/actions/runs/46275118222/job/141384513960)

Der Zielbranch stand bei der Schlussprüfung auf `abb51d0ece313e34faa778f37ec04c1aaacb87f0`. Die drei hinzugekommenen Commits ergänzen ausschließlich `docs/PROJECT_STATUS.md`. Der Arbeitsbranch behält den getesteten Freigabecommit als Basis.

## Varianten

| Build-Type | Paket-ID | `BuildConfig.UPDATE_CHANNEL` | Versionscode / Versionsname |
| --- | --- | --- | --- |
| `debug` | `de.meinhelfer.tag` | `dev` | 102 / `0.97.0-dev.1` |
| `release` | `de.meinhelfer.tag.stable` | `stable` | 102 / `0.97.0-dev.1` |
| `lab` | `de.meinhelfer.tag.lab` | `disabled` | 102 / `0.97.0-dev.1-lab` |

Alle Varianten teilen den Namespace `de.meinhelfer.tag` und die vorhandenen Hauptquellen. Die unveränderte Debug-Paket-ID und Signaturkonfiguration erhalten die Voraussetzungen für den bisherigen DEV-Datenbereich. Android weist Stable über die separate Paket-ID einen eigenen privaten App-Datenbereich zu. Ein installierter DEV-Stand mit verifiziertem APK, Versionscode und Signer war für diesen Auftrag nicht verfügbar. Ein In-place-Update und Datenkontinuität auf einem Gerät wurden deshalb nicht nachgewiesen.

## Geänderte Dateien

| Pfad | Änderung |
| --- | --- |
| `app/build.gradle.kts` | Stable-Suffix, feste Kanäle in generiertem `BuildConfig` und Widget-Label pro Variante. |
| `app/src/main/AndroidManifest.xml` | Platzhalter am Label des vorhandenen Widgets. Stable übernimmt weiterhin „Mein Helfer“. |
| `app/src/debug/res/values/strings.xml` | DEV-Labels für Launcher, beide Teilen-Filter und Widget. |
| `app/src/debug/res/mipmap-anydpi-v26/ic_launcher.xml` | Farbiges DEV-Abzeichen auf dem vorhandenen Launcher-Motiv. |
| `app/src/debug/res/mipmap-anydpi-v26/ic_launcher_round.xml` | Gleiches Abzeichen für das runde Launcher-Symbol. |
| `app/src/debug/res/drawable/ic_launcher_monochrome.xml` | DEV-Schriftzug im getönten Launcher-Symbol mit dem vorhandenen Sonnen-Herz-Motiv. |
| `app/src/test/java/de/meinhelfer/tag/update/BuildIdentityContractTest.kt` | Vier JUnit-Tests gegen den tatsächlich generierten `BuildConfig` jeder Variante. |
| `docs/work-02/CODEX-MH04-A-REPORT.md` | Nachweise, Einschränkungen und Rücknahme. |

Die Varianten verwenden die vorhandenen Dichtevarianten des Launcher-Vordergrunds. `minSdk` ist 26, daher genügen die zugelassenen adaptiven Icon-Overlays. Für Lab gelten der bisherige Launcher, die Lab-Startprüfungen und die Originalressourcen.

## Lokale Build-Sicherheit

Der isolierte Sparse-Checkout schloss `app/debug.keystore` aus. Die APK-Builds liefen mit leerem `ANDROID_USER_HOME`, deaktiviertem Build- und Konfigurationscache und einem temporären Gradle-Init-Skript. Dieses setzte die drei `signingConfig`-Referenzen in `androidComponents.finalizeDsl` auf `null`, also vor der Varianteerstellung. Der Aufgabenplan prüfte den Signaturprovider jeder `package*`-Aufgabe und brach bei Signiereingaben oder Signieraufgaben ab. Die drei per Typ geprüften `write*SigningConfigVersions`-Aufgaben schreiben ausschließlich Signaturversions-Metadaten. Die Negativkontrollen für `signingReport` und eine künstliche injizierte Signieroption brachen wie erwartet vor Ausführung ab. Die bestehende Schlüsseldatei wurde weder ausgecheckt noch geöffnet oder benutzt.

Gradle 8.11.1, Temurin JDK 17, AGP 8.10.1, Android SDK 35 und Build-Tools 35.0.0. Room exportierte das Schema für die JVM-Tests in das temporäre Testverzeichnis. Die Tests lasen dort die vorhandenen Repository-Fixtures über symbolische Links zu `docs` und `daten`.

### Ausgeführte Gradle-Kommandos

Im isolierten Checkout lief Gradle mit den unten genannten Optionen. `MH04_WORK` verweist auf `/tmp/mh04-a-verification`. Die Baseline lief vor den Quelländerungen. Der Dry Run mit Prüfung der drei APK-Paketaufgaben lief für beide Stände.

```bash
MH04_WORK=/tmp/mh04-a-verification
g=(gradle --no-daemon --no-build-cache --no-configuration-cache --no-parallel
   --max-workers=2 -I "$MH04_WORK/unsigned.init.gradle")

"${g[@]}" :app:assembleDebug :app:assembleRelease :app:assembleLab --dry-run
"${g[@]}" :app:signingReport --dry-run
"${g[@]}" -Pandroid.injected.signing.key.alias=mh04-synthetic :app:assembleDebug --dry-run

"${g[@]}" :sunny-core:test :sunny-runtime-android:testDebugUnitTest \
  :sunny-runtime-android:testReleaseUnitTest :app:testDebugUnitTest \
  :app:assembleDebug :app:assembleRelease :app:assembleLab

"${g[@]}" :sunny-core:test --rerun :sunny-runtime-android:testDebugUnitTest --rerun \
  :sunny-runtime-android:testReleaseUnitTest --rerun :app:testDebugUnitTest \
  :app:testReleaseUnitTest :app:testLabUnitTest \
  :app:assembleDebug :app:assembleRelease :app:assembleLab
```

Das Verifikationsskript prüfte zuerst im Dry Run alle drei Meldungen `no package signing inputs`. Die beiden negativen Dry Runs mussten mit der vorgesehenen Schutzmeldung abbrechen. Frühe Konfigurationsläufe wurden wegen fehlender Build-Tools, des Hooks im einbezogenen Core-Build und der zunächst zu breiten Sperre für Metadaten-Aufgaben abgebrochen. In diesen Läufen wurden keine APKs erzeugt.

<details>
<summary>Temporäres Gradle-Init-Skript für die unsignierte Prüfung</summary>

```groovy
gradle.beforeProject { project ->
    project.pluginManager.withPlugin('com.android.application') {
        if (project.path != ':app') {
            throw new GradleException("Unexpected Android application project: ${project.path}")
        }
        def injectedSigning = project.providers.gradlePropertiesPrefixedBy('android.injected.signing.').get()
        if (!injectedSigning.isEmpty() || project.properties.keySet().any { it.startsWith('android.injected.signing.') }) {
            throw new GradleException('Injected Android signing options are forbidden')
        }
        def testDirectory = new File('/tmp/mh04-a-verification/app-test-working')
        project.tasks.withType(org.gradle.api.tasks.testing.Test).configureEach {
            workingDir testDirectory
        }
        project.extensions.getByName('androidComponents').finalizeDsl { android ->
            def expected = ['debug', 'release', 'lab'] as Set
            if (android.buildTypes.names != expected) {
                throw new GradleException("Unexpected Android build types: ${android.buildTypes.names}")
            }
            android.buildTypes.configureEach { signingConfig = null }
            android.buildTypes.each { type ->
                if (type.signingConfig != null) {
                    throw new GradleException("Signing remains enabled for ${type.name}")
                }
                project.logger.lifecycle("MH04-A: signing disabled in finalized DSL for ${type.name}")
            }
            project.extensions.getByName('ksp').arg('room.schemaLocation', new File(testDirectory, 'schemas').path)
            project.ext.mh04SigningDisabled = true
        }
    }
}

gradle.taskGraph.whenReady { graph ->
    def metadataTasks = ['Debug', 'Release', 'Lab'].collect { ":app:write${it}SigningConfigVersions".toString() }
    def forbidden = graph.allTasks.findAll { task ->
        def metadataOnly = task.path in metadataTasks &&
            task.class.classLoader.loadClass('com.android.build.gradle.internal.tasks.SigningConfigVersionsWriterTask').isInstance(task)
        task.name.toLowerCase(java.util.Locale.ROOT).contains('sign') && !metadataOnly
    }
    if (!forbidden.isEmpty()) {
        throw new GradleException("Signing task forbidden: ${forbidden*.path}")
    }
    if (gradle.parent != null && gradle.rootProject.name == 'sunny-core') {
        return
    }
    def app = gradle.rootProject.findProject(':app')
    if (app == null || !app.ext.has('mh04SigningDisabled')) {
        throw new GradleException('Unsigned app DSL was not finalized')
    }
    def packageTasks = ['Debug', 'Release', 'Lab'].collect { ":app:package${it}".toString() }
    graph.allTasks.findAll { it.path in packageTasks }.each { task ->
        def signing = task.class.getMethod('getSigningConfigData$gradle_core').invoke(task)
        if (signing.signingConfigData.isPresent() || signing.signingConfigFileCollection != null ||
            signing.signingConfigValidationResultDir.isPresent()) {
            throw new GradleException("Unexpected signing input for ${task.path}")
        }
        app.logger.lifecycle("MH04-A: no package signing inputs for ${task.path}")
    }
}
```

</details>

### Auswertung

Die Zähler stammen aus den Gradle-JUnit-XML-Dateien in `build/test-results/<Testtask>` der jeweiligen Module. Je Variante wurden APK-Label, Paket, Version und Launcher mit AAPT geprüft, Berechtigungen und Komponenten mit dem gepackten Manifest abgeglichen und App-Symbole über die Ressourcentabelle aufgelöst. Der lokale Python-Vergleich prüfte die innere APK-Struktur und verglich die referenzierten Originaldateien per SHA-256.

```bash
python3 "$MH04_WORK/junit_counts.py" baseline  # Vor dem Wechsel auf den neuen Quellstand
python3 "$MH04_WORK/junit_counts.py" final
python3 "$MH04_WORK/apk_checks.py" baseline   # Referenz-APKs vor dem Neubuild sichern
python3 "$MH04_WORK/apk_checks.py" final
sha256sum -c "$MH04_WORK/baseline-schema.sha256"
git diff --cached --check
```

Je APK rief der Vergleich die folgenden SDK-Tools auf. `APK` bezeichnet die jeweilige `app-<variant>-unsigned.apk`. `apksigner verify` musste mit Exitcode 1 abbrechen. Zusätzlich prüfte der Vergleich das Fehlen von JAR-Signaturdateien, APK-Signierblock und `.idsig` sowie erfolgreiches ZIP-Alignment.

```bash
"$ANDROID_HOME/build-tools/35.0.0/aapt" dump badging "$APK"
"$ANDROID_HOME/build-tools/35.0.0/aapt" dump permissions "$APK"
"$ANDROID_HOME/build-tools/35.0.0/aapt" dump xmltree "$APK" AndroidManifest.xml
"$ANDROID_HOME/build-tools/35.0.0/aapt2" dump resources "$APK"
"$ANDROID_HOME/build-tools/35.0.0/apksigner" verify --verbose "$APK"
"$ANDROID_HOME/build-tools/35.0.0/zipalign" -c -P 16 4 "$APK"
```

## Testergebnisse

| Suite | Baseline | Arbeitsstand |
| --- | ---: | ---: |
| Sunny Core | 208 | 208 |
| Android-Adapter Debug | 14 | 14 |
| Android-Adapter Release | 14 | 14 |
| MeinHelfer Debug | 93 | 97 |
| MeinHelfer Release | | 97 |
| MeinHelfer Lab | | 97 |
| **JUnit-Ausführungen gesamt** | **329** | **527** |

Jede ausgeführte Suite meldete **0 Fehler, 0 Fehlschläge und 0 Skips**. Auf denselben Tasks wie in der Baseline liefen 333 Tests, darunter vier neue Debug-Prüfungen. Die zusätzlichen Release- und Lab-Läufe wiederholten je 93 vorhandene App-Tests und führten die vier neuen Tests jeweils für ihre eigene Variante aus.

| JUnit-Prüfung | Debug | Release | Lab |
| --- | --- | --- | --- |
| `applicationIdMatchesBuildType` | bestanden | bestanden | bestanden |
| `updateChannelIsFixedForBuildType` | bestanden | bestanden | bestanden |
| `namespaceRemainsShared` | bestanden | bestanden | bestanden |
| `versionMatchesExistingBuildType` | bestanden | bestanden | bestanden |

Das für den Migrationstest exportierte Room-Schema 31 war per SHA-256 identisch mit der Baseline.

## APK-Prüfungen

Alle drei Build-Types wurden erfolgreich assembliert. Der Vergleich bestand **42 benannte APK-Prüfungen** sowie die Signatur- und Alignment-Prüfung pro APK. Die drei Referenz-APKs waren ebenfalls unsigniert und ausgerichtet.

| Prüffeld | Ergebnis |
| --- | --- |
| Paket und Version | Paket-IDs gemäß Variantentabelle, Versionscode 102 in allen drei APKs, bisherige Versionsnamen bestätigt. |
| FileProvider | `de.meinhelfer.tag.fileprovider`, `de.meinhelfer.tag.stable.fileprovider` und `de.meinhelfer.tag.lab.fileprovider`. Jeder Provider ist nicht exportiert und kann Uri-Berechtigungen erteilen. |
| Datensicherung | `allowBackup=false` in allen drei APKs. |
| DEV-Launcher | `MainActivity`, Label „MeinHelfer DEV“, DEV-Abzeichen in normalem und rundem Icon, DEV-Schriftzug im getönten Icon. Alle fünf Original-Vordergrunddichten sind bytegleich zur Referenz. |
| DEV-Teilen und Widget | Beide Teilen-Filter zeigen „DEV – Als Dokument ablegen“. Das Widget zeigt „Mein Helfer DEV“. |
| Stable-Erscheinungsbild | `MainActivity`, „Mein Helfer für den Tag“, beide Teilen-Labels „Als Dokument ablegen“ und Widget-Label „Mein Helfer“. Normales und rundes adaptives Icon, Hintergrundfarbe, alle Vordergrunddichten und monochrome Vorlage stimmen mit der Release-Referenz überein. |
| Lab-Isolation | `LabApplication`, ausschließlich `LabActivity` als Launcher, „MeinHelfer DevTools“ und Originalsymbol. Das gepackte Lab-Manifest stimmt strukturell vollständig mit der Referenz überein. Die produktiven Start-, Health-Connect-, Widget- und Erinnerungs-Komponenten fehlen wie in der Referenz. |
| Berechtigungen | Alle drei Varianten entsprechen jeweils ihrer Referenz. Der Name der privaten AndroidX-Signaturberechtigung `DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` folgt der Stable-Paket-ID. Schutzstufe und sonstige Attribute sind identisch. Die gesperrten produktiven Rechte fehlen weiterhin im Lab. |
| Signatur und Alignment | Drei `-unsigned.apk`-Dateien, ohne gültige Signatur, JAR-Signaturdateien, APK-Signierblock oder `.idsig`. ZIP-Alignment einschließlich 16-KiB-Check bestanden. |

| Lokale APK | SHA-256 |
| --- | --- |
| `app-debug-unsigned.apk` | `c3d28977d0a20f25f6b617e60284273ec01b02d446be4bae6adf5c9ad9ca1b83` |
| `app-release-unsigned.apk` | `162815a0f0b38247282b1ff8163041cc9bdfc88166c147dedabb7602270b04fb` |
| `app-lab-unsigned.apk` | `b44eff9b060a400526de95fe64b5e7bbad842a3c633921f4c1279d8cdf6d3db3` |

Der Release-Teil durchlief auch `lintVitalRelease`. Im Referenz-Build meldete Gradle bestehende Kotlin-Deprecations und native Bibliotheken, deren Symbole lokal nicht entfernt werden konnten. Beide Builds waren erfolgreich.

## Draft, Grenzen und Rücknahme

Der Diff umfasst ausschließlich die acht freigegebenen Pfade. Der vorhandene PR-Workflow würde bei App-Änderungen Debug und Lab regulär signieren und die APKs hochladen. Der Commit trägt daher `[skip ci]`, damit das Öffnen des Drafts diesen Workflow auslässt. Die lokale Verifikation ersetzt keinen unabhängigen CI-Nachweis. Die Repository-Workflows wurden nicht geändert oder manuell ausgelöst. [GitHub-Dokumentation zum Commit-Marker](https://docs.github.com/actions/how-tos/manage-workflow-runs/skip-workflow-runs)

Die Prüf-APKs blieben lokal. Es gab keine Installation, Signierung, Veröffentlichung, Zusammenführung, Sicherheits-FIX-Ausführung oder Datenmigration. Die gepackten Ressourcen wurden geprüft. Die Darstellung auf Geräten, ein DEV-In-place-Update und Laufzeit-Datentrennung sind damit noch nicht abgenommen.

`BuildConfig.UPDATE_CHANNEL` liefert MH04-B/G08 die feste Kanalidentität. UpdateChecker, Backup, Restore, Datenbank, Sunny Brain und deren Laufzeitpfade bleiben außerhalb dieses Diffs. Die bisherige Update-Sicherheit gilt fort. Stable ist bis B/C und den G01/G07/P0-Freigaben ausschließlich ein unsignierter interner Prüfkandidat.

Vor einer Integration lässt sich die Änderung durch Schließen des Drafts zurücknehmen. Nach einer separat genehmigten Integration lässt sich der isolierte MH04-A-Commit per `git revert <MH04-A-Commit>` zurücknehmen. Daten oder installierte Apps waren an dieser Implementierung nicht beteiligt.
