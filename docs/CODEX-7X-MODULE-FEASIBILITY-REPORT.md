# CODEX-7X · Machbarkeitsstudie zum Sunny-Modulökosystem

## Kurzfassung

Sunny kann als eigenständige, lokal arbeitende Assistentin wachsen, wenn Anwendungen ihre Fähigkeiten gezielt veröffentlichen und ihre Daten und Aktionen selbst kontrollieren. Für Sunny als Modulentwicklerin ist die früheste belastbare Stufe ein lokaler Entwurfsassistent. Er kann Wünsche strukturieren, vorhandene Fähigkeiten kombinieren, fehlende Schnittstellen benennen und Varianten mit synthetischen Daten prüfen. Das setzt einen abgegrenzten Funktionskatalog und deterministische Prüfungen voraus. Ob ein kleines Modell die Entwürfe gegenüber Formularen und Regeln messbar verbessert, ist offen.

Vorläufige Empfehlung für eine spätere Untersuchung ist **A, ein statisch gebundener Kern mit einem begrenzten deklarativen Baukasten**. Variante **B, getrennte Apps mit versioniertem IPC**, lohnt eine eigene Prüfung, sobald eine konkrete Zusammenarbeit zwischen zwei APKs einen bestätigten Nutzen hat. Variante **C, kontrollierte externe Entwicklungsunterstützung**, kann die Arbeit an neuen Entwürfen oder Adaptern unterstützen. Sie ist wegen Datenfreigabe, Anbieterabhängigkeit und Ergebnisprüfung als optionaler Entwicklungskanal geeignet. Keine Variante ist beschlossen. Sunny Brain und seine Geräteabnahme haben Vorrang.

## 1. Auftrag, Basis und Evidenz

Die Studie ist auf Analyse, Konzeption und Dokumentation beschränkt. Der temporäre Auftrag 7X gibt weder Entwicklungsstufen noch Architektur, Änderungen an Guard oder neue Rechte frei. Projektzentrale ist der aktive Chat 00/1. Die Bestandsaufnahme stützt sich auf den Arbeitsauftrag `20dd57e4f0083342749d18d5d3951cfb51148142` und die Ausführungsfreigabe `03430c2daeffe2202a2653f1885f0cd039da65e6`. Letzterer war der verifizierte HEAD von `entwicklung/sunny-2` bei der Bestandsaufnahme. Die separaten HEADs von Brain und Launcher stehen in der Evidenzmatrix. [Arbeitsauftrag][auftrag] · [Freigabe und Status][status] · [Integrations-HEAD][base]

Arbeitsregeln und Eigentümerschaft wurden gegen die Basis gelesen. Die Architektur und Roadmap geben Produkttrennung, lokalen Vorrang, Datenhoheit und getrennte Freigaben vor. Der dokumentierte Status ergänzt ältere Entwurfsvermerke in den Arbeitspaketen um die inzwischen erfolgten Abnahmen. Die Inhalte der Fachchats 01, 06, 07, 11 und 15 sowie der referenzierten Brain-/Reaction-Matrix-Pages lagen für diese Studie nicht vor. Eine dort womöglich weiter präzisierte Anforderung ist eine Quellenlücke. Gerätebeobachtungen verwende ich nur im dokumentierten Umfang. [AGENTS.md][agents] · [Projektregeln][rules] · [Architektur][arch] · [Roadmap][roadmap] · [Arbeitspakete][packages] · [Dateizuständigkeiten][ownership] · [Chatindex][chat]

| Gegenstand | Evidenz und Reifegrad | Was sich daraus ableiten lässt |
| --- | --- | --- |
| MeinHelfer | **Code auf Integrations-HEAD.** `SunnyCapabilities` ist Metadatenkatalog mit Status und Freigabeklassen. `SunnyLocalEngine` ist ein Vertrag mit separatem Routing. `Steuerwerk` reagiert im Host auf explizite Zu- und Absagen. `SunnyActionGuard` nutzt für die so geschützten Aktionen einen Android-Biometrieprompt mit sicherer Gerätesperre als zulässiger Alternative. Anwendungsdaten bleiben in der App. | Bestandsfunktionen vor einer Extraktion einzeln inventarisieren. Der Katalog ist kein Nachweis, dass jeder Eintrag als Sunny-Connect-Fähigkeit bereitsteht. Hostprompt und Core-Policy haben verschiedene Aufgaben. [Katalog][legacy-cat] · [Lokaler Vertrag][legacy-engine] · [Steuerwerk][steuer] · [Host-Guard][legacy-guard] · [Hostmanifest][host-manifest] |
| Core und Android-Runtime | **Integrierte Grundlagen.** `SunnyOrchestrator` validiert Eingaben, trennt Routing und Aktionsprüfung und akzeptiert im Klassifikationspfad exakt `ACK` oder `CLARIFY`. `AllowedForReview` ist ein Prüfergebnis. `OnlineSelected` ist Routenauskunft. Integrierter Android-Adapter hat eine gesonderte Zugriffskontrolle für den Modellbetrieb. | Regeln und typisierte Fehler sind direkt übertragbare Muster. Ein ausgefallener lokaler Lauf fällt in diesem Pfad auf Regeln zurück. Weder Modelltext noch die Routenwahl lösen selbst Ausführung oder Netztransport aus. [Orchestrator][core] · [Routing][routing] · [Modellzugriff][access] |
| Memory 6C.1 und Conversation 6B.4 | **Integrierte synthetische Grundlagen.** `InMemoryStore` mit Scope, Opt-in, Limits und Korrektur/Löschung. Der Gesprächsvertrag begrenzt Verlauf und Text in UTF-16-Einheiten und kapselt Antworten als untrusted. Für den Code-Merge `545679dce2ab8fcd375f15709fd7627d6dad6cc4` dokumentiert das Projekt 160 Core- und 281 aggregierte Runtime-Testausführungen ohne Fehler. | Ein Entwurfsdialog kann an diese Vertragsideen anknüpfen. Aufbewahrung über Neustarts, zuverlässiger Widerruf bereits entnommener Snapshots, echte Tokenbudgets, native Unterhaltung und sichere Integration in Host-Lebenszyklen bleiben offen. [Memory][memory] · [Conversation][conversation] · [Historischer CI-Lauf][combined] · [Projektstatus][status] |
| Sunny Standalone und Connect | **Integrierter Prototyp.** Eigene App-ID `de.meinhelfer.sunny.devtools`; `MockConnect` enthält zwei synthetische Lesefähigkeiten für Aufgaben und Termine, Version 1, je 1–5 Einträge, prozesslokale Test-Grants, Eingabe- und Ausgabeprüfung. Der Scope endet am Prozess; kein produktiver Hostdienst. V0.3: der Owner meldete unter anderem separates Starten, Avatar, Offline-TTS, Update im selben Paket und synthetische Abfragen. | Beste Grundlage für einen Simulationsfall. Das Mock zeigt Vertragsformen und Abweisungen. Es beweist weder App-übergreifende Identität noch zugelassene Nutzung echter Hostdaten. Der Integrationsbaum enthält auch Brain-Quellen und die Standalone-Builddatei weist v0.4 aus. Das allein ist keine native Abnahme. [MockConnect][mock] · [Standalone-Build][pocbuild] · [Projektstatus][status] |
| Modulregistry 7A | **Abgenommener Entwurf**, integriert über PR #14 bei `9e17d7039169e709b3871f9fc800a32525598e61`. Manifeste verweisen auf fest konfigurierte Adapter, mit getrennten Modul- und Fähigkeitsschemata, Herkunft, Aktivierung, Abhängigkeiten und Widerruf. Die 16 Registry-Fälle sind geplant. | Der Workflow-Baukasten wäre eine ausdrücklich später zu prüfende Erweiterung. `MockConnect.CapabilityRegistry` ist ein kleiner fester Katalog und weist keine Implementierung der 7A-Registry nach. [7A-Entwurf][registry] · [PR #14][pr14] · [MockConnect][mock] |
| Sunny Brain | **Separater HEAD** `7650797292821eea89adb7504563cf124e525d8c` auf `entwicklung/sunny-v04-brain`. Der Status dokumentiert 0.4.1-Diagnose und erfolgreiches geschütztes Signieren. Ein früherer Offline-Geräteversuch mit v0.4 meldete Modellimport und zwei abgewiesene Klassifikationen. Für 0.4.1 steht die native Geräteauswertung im Projektstatus aus. | Modellimport, synthetische CI und Signatur belegen für sich keine erfolgreiche Inferenz auf dem Zielgerät. Freie Unterhaltung und Workflow-Erzeugung bleiben gesonderte Untersuchungen. [Brain-HEAD][brainhead] · [Diagnosepfad][braincode] · [Geräteabnahme][braingate] · [Signierlauf][brainsign] |
| Sunny Launcher | **Separater Draft PR #18**, HEAD `9300b3c734deb963234bdb2034d6ae820154a0f5`. Manifest und Quellen zeigen eine normale Start-App, `MAIN/LAUNCHER`-Sichtbarkeit und explizite Taps. Berichteter CI-Lauf mit 183 Tests und isoliertem Testartefakt. Der Owner meldete erste sichtbare Geräteprüfung für Start, Avatar, Uhr, App-Katalog, Designmenü und Navigation. | Optionaler UI-Host mit erster visueller Evidenz. Vollständige Interaktions- und Geräteabnahme, eine Brain-Verbindung und der offizielle Entwicklungsstart stehen aus. Die Testsignatur begründet keine dauerhafte Update-Identität. [PR #18][pr18] · [Manifest][launcher-manifest] · [Launcher-Bericht][launcher-report] · [Historischer CI-Lauf][launcher-ci] |
| DAW-Studio und Emotion Studio | **Zukunftsbeispiele.** 7A zeigt eine synthetische DAW-Spurliste. Das Emotion-Studio-Backlog skizziert Import, Vorschau und Medienbibliothek. | Die Untersuchung verwendet hypothetische Verträge. Der Baum und die gelesenen Quellen belegen keine produktive DAW-Integration oder Studio-Importstrecke. [7A-Entwurf][registry] · [Roadmap][roadmap] · [Emotion-Studio-Backlog][emotion] |

`app` und `sunny-runtime-android` sind im Root-Build eingebunden. `sunny-core` ist ein JVM-Projekt, `sunny-standalone-poc` ein separates Gradle-Projekt. Die Android-Builddateien der untersuchten Basis nennen minSdk 26 und targetSdk 35. Das ist ein Entwicklungsstand und eine Vorgabe für die Prüfmatrix, keine Aussage über zukünftige Store-Zulassung. [Root-Settings][settings] · [MeinHelfer-Build][appbuild] · [Standalone-Build][pocbuild]

## 2. Modulklassen und Zuständigkeiten

| Klasse | Einheit | Bedarf und Grenze |
| --- | --- | --- |
| Allgemeine Core-Fähigkeit | Logische Funktion in einer geteilten Bibliothek oder einem fest gebundenen Dienst | Erforderlich für appunabhängige Regeln, Formatierung, barrierearme Ausgabe und später allgemeine Medienanalyse. Mehrere Hosts können denselben Vertrag nutzen. Produktbezogene Daten und Semantik bleiben beim Host. |
| Deklaratives Fähigkeits-, Workflow- oder Wissenspaket | Manifestbeschreibung, begrenzter Ablauf oder versionierte Inhalte als Daten | 7A beschreibt fest gebundene Fähigkeiten. Eine spätere Workflow-Datei komponiert verfügbare Operationen. Wissensinhalte brauchen Herkunft, Lizenz und Aktualität und bleiben untrusted. |
| Eigener Host-Adapter | Buildkomponente oder fest implementierte Dienstgrenze in MeinHelfer bzw. DAW | Erforderlich, sobald Sunny echte Hostfunktionen nutzt. Der Adapter kennt Fachlogik, Rechtekontext und Datenmodell. Eine interne Modell- oder Datenbankstruktur wird kein Connect-Vertrag. |
| Unabhängige Android-Begleitapp | Separat installierbares, signiertes Produkt mit eigener Sandbox | Optional für eigenständig nutzbare, getrennt aktualisierte Produkte mit unterstützter IPC. Ein weiteres APK lohnt sich bei eigener Funktion oder notwendiger Produktgrenze. |
| UI-/Host-Modul | Optionale Oberfläche im Produkt oder als eigenes APK | Launcher ist eine Eingabe- und Ausgabefläche. Eine Nutzeraktion kann als typische Anfrage an Sunny weitergereicht werden. Gespräch, Rechte und fachliche Ausführung haben eigene Zuständigkeiten. |
| Medien-/Modellpaket | Versionierte Inhalte oder Gewichte, vom vorhandenen Backend interpretiert | Optional. Getrennte Prüfungen für Rechte an Inhalten, Formate, Größe, RAM, Backendkompatibilität und Rücknahme. Medien sind untrusted, und Modellgewichte sind mit Parser- und Runtime-Risiken verbunden. |
| Hybrid-Dienst | Separat betriebener Service mit versionierter Schnittstelle | Optional bei begründetem Bedarf an externer Rechenleistung oder aktuellen Quellen. Datenübermittlung, Zweck und Laufzeitverhalten verlangen eigene Nachweise und Freigaben. |

Ein Gradle-Modul organisiert Builds. Ein APK definiert unter anderem Installations- und Updategrenzen. Eine Capability ist ein fachlicher Vertrag. Beispielsweise könnte die DAW-Capability „Spurmetadaten lesen“ in einem eigenen APK implementiert sein und in mehreren rein deklarativen Workflows vorkommen. Aus Wiederverwendung folgt keine Befugnis, Daten zu lesen oder von einem Host an den anderen weiterzureichen. [Projektarchitektur][arch] · [Android Application Sandbox][sandbox]

## 3. Drei konkurrierende Zielarchitekturen

### A · Lokale Plattform mit statischen Adaptern und lokalem Baukasten

Sunny bündelt Core, Registry, Validator und Workflow-Interpreter lokal. Ein Build legt fest, welche Fähigkeiten an geprüfte Adapter gebunden sind. Ein lokaler Entwurf kombiniert ausschließlich diese Ziele. Eigene Hosts können denselben Vertrag zunächst in ihrem Prozess verwenden und bleiben ohne Sunny benutzbar. Die unmittelbare Erweiterungsfläche sind Daten, geprüfte Workflows und Inhalte. Eine neue primitive Fähigkeit erfordert eine Änderung am zuständigen Produkt. Ein zentraler Sunny-Prozess kann unter A keine internen Adapter anderer APKs aufrufen.

```mermaid
flowchart LR
    UI["Sunny oder optionale Oberfläche"] --> Core["Sunny Core und Regeln"]
    Core --> Draft["Workflow-Entwurf und Validator"]
    Draft --> Reg["Lokale Registry"]
    Core --> Connect["Connect im selben Prozess"]
    Reg --> Connect
    Connect --> Guard["Guard prüft Aufruf"]
    Guard --> Adapter["Fest eingebundener Adapter"]
    Adapter --> Data["Hostdaten oder Testdaten"]
```

### B · Föderation eigenständiger Apps mit Connect über IPC

Sunny führt lokal Dialog und Planung. Jede kooperierende App implementiert einen versionierten Dienst, veröffentlicht die zugelassenen Fähigkeiten und entscheidet bei jedem Aufruf über Zugriff und Wirkung. Ein Companion-APK ist für zusätzliche ausführbare Logik möglich. Launcher bleibt optional und kann Requests an eine Sunny-Oberfläche oder einen eigens freigegebenen Dienst übergeben. Die Bindung eines Moduls an einen Host ergibt sich aus überprüfter Anbieteridentität und kompatiblen Verträgen. Eigenständige Updates machen Kompatibilität, Testmatrix und Entzug schwieriger. Android-AIDL verlangt Rückwärtskompatibilität nach Veröffentlichung. [AIDL][aidl]

```mermaid
flowchart LR
    Launcher["Optionaler Launcher"] --> Sunny["Sunny APK"]
    Sunny --> Broker["Connect und Registry in Sunny"]
    Broker -->|"Versionierte IPC"| Host["Host APK"]
    Host --> HG["Host-Guard und Adapter"]
    HG --> D["Private Hostdaten"]
    Broker -->|"Versionierte IPC"| Companion["Eigenständige Begleitapp"]
```

### C · Lokale Laufzeit mit kontrollierter externer Entwicklung

Sunny hält Registry, Entscheidungen, Simulation des importierten Ergebnisses und die Ausführung lokal. Externe Entwicklung bekommt pro Auftrag eine explizit freigegebene, synthetische Spezifikation. Ein externer Dienst kann Varianten, Testmaterial oder einen Codeentwurf zurückgeben. Neues Android-Verhalten gelangt erst über eine getrennte Build-, Review-, Signier- und Installationskette ins Produkt. Ein künftiger Server zur Laufzeit wäre eine weitere, separat freizugebende Capability mit sichtbarer Online-Abhängigkeit. C beantwortet vor allem die Frage, wo Erweiterungen entworfen werden. Für Zugriff auf getrennte Host-APKs benötigt C weiterhin eine Hostintegration wie unter B.

```mermaid
flowchart LR
    Need["Lokaler Entwurf"] --> Consent["Synthetisches Paket und Freigabe"]
    Consent -->|"Begrenzter Auftrag"| Remote["Externe Entwicklungsumgebung"]
    Remote --> Candidate["Ungeprüftes Artefakt"]
    Candidate --> Validate["Lokale Vertragsprüfung und Simulation"]
    Candidate --> Build["Separates Review, Build und Signatur für Code"]
    Validate --> Local["Lokale Registry nach Freigabe"]
    Build --> Install["Explizite Android-Installation nach Freigabe"]
```

### Vergleich anhand gleicher Aufgaben

| Szenario | A · Lokal/statisch | B · Getrennte Apps | C · Externe Entwicklung, lokale Laufzeit |
| --- | --- | --- | --- |
| Aufgabenvorschau in MeinHelfer | Fest gebundener Hostadapter oder synthetischer Standalone-Ablauf. | In Sunny möglich, sobald MeinHelfer eine geeignete, eng begrenzte Lesefähigkeit bereitstellt. | Externe Hilfe könnte aus Fixtures eine Vorlage liefern. Die spätere Ausführung hängt weiterhin vom Hostvertrag ab. |
| DAW-Spurliste und Medienvorschau | DAW-Metadaten nur im eigenen Host oder aus ausdrücklich geöffnetem Export. Allgemeine Medienregeln sind wiederverwendbar. | Live-Metadaten über die DAW-App mit getesteter API. Große Medien bleiben beim Host oder werden kontrolliert gestreamt. | Nützlich für Fixture- und Vertragsentwürfe, gegebenenfalls bei komplexer Audioentwicklung. Reale Projekte verbleiben beim Host. |
| Launcher mit Sunny-Einstieg | Normale Oberfläche mit App-Start per Tap und ggf. explizitem Einstieg zu Sunny. | Optionaler UI-Client kann einen passenden Connect- oder UI-Vertrag nutzen. | Externe Entwurfshilfe kann die Oberfläche prüfen, liefert aber keine Plattformrechte. |
| Emotion-Studio-Paket | Naheliegend als lokaler Medienimport mit Vorschau und Rücknahme. | Separate Studio-App nur bei eigenständigem Nutzen. Übergabe über begrenzte Nutzerauswahl. | Optionale Medienerstellung erfordert zusätzliche Rechte-, Zweck- und Datenprüfung. Lokale Aktivierung überprüft das Endergebnis. |
| Nicht kooperierende Fremd-App | App öffnen, zulässigen Deep Link verwenden oder Nutzer um Export bitten, sofern vorhanden. | Gleiche Grenze. Für Connect fehlt die Gegenstelle. | Gleiche Grenze. Höhere Modellqualität schafft keine unterstützte Schnittstelle. |

| Kriterium | A | B | C |
| --- | --- | --- | --- |
| Relativer Aufwand | **Niedrig bis mittel** für einen read-only Simulationsausschnitt. Hoch bei wachsender eigener Sprache. | **Hoch**, da mindestens zwei Releasezyklen, Identität, Fehlerfälle und Gerätekombinationen gepflegt werden. | **Mittel** bei manuellen synthetischen Entwurfsaufträgen. **Sehr hoch** bei dauerhaftem Dienstbetrieb, Lieferkettenprüfung und laufenden SDK-Updates. |
| Sicherheit und Datenschutz | Kleine externe Angriffsfläche. Fest gebundener Adapter im Prozess teilt dessen Rechte. Import und Interpreter brauchen Grenzen. | Plattform-Sandbox trennt Apps und Daten. Exponierte IPC, Anbieteridentität und Grantprüfung erhöhen die Prüfpflichten. | Weitere Vertrauensgrenze und Lieferkette. Lokale Laufzeit lässt sich erhalten, wenn Übermittlung ausdrücklich begrenzt ist und Ergebnisse überprüft werden. |
| Portabilität und Android-Kompatibilität | Datenschema und Regeln gut portierbar. Android-Adapter bleiben plattformgebunden. | Fähigkeiten portierbar, Binder/AIDL und APK-Identität Android-spezifisch. Abweichende Geräteprofile und Updates im Test. | Entwurfsworkflow grundsätzlich portierbar. Provider-API und Toolchain können binden. Android-Vertriebsvorgaben gelten für ausgelieferten Code weiter. |
| Offline | Nach Bereitstellung für lokale Eingaben vollständig. | Funktionsfähig, wenn beide Apps installiert und verfügbar sind und die Capability offline arbeitet. | Entwurfsunterstützung benötigt Verbindung. Geprüfte lokale Artefakte bleiben offline nutzbar. |
| Wartbarkeit | Ein festes Vokabular und wenige Adapter reduzieren Varianten. Doppelte Hostintegration und spätere DSL-Migration sind Kosten. | Hostteams können unabhängig liefern. Gemeinsame Vertrags- und Zertifikatsmigration erhöht laufenden Aufwand. | Anbieter, Freigabefluss, Tests und Herkunft kommen zusätzlich zur lokalen Wartung hinzu. |
| Nutzererlebnis | Wenig Installationsaufwand. Erklärbare Grenzen bei fehlenden Fähigkeiten. | Echte App-Zusammenarbeit. Mehr Einrichtungs-, Update- und Fehlerzustände im Alltag. | Gute Entwurfsunterstützung ist möglich. Übermittlung, Wartezeit und Review können Routineaufgaben verteuern. |
| Erweiterbarkeit | Hoch für wiederholbare Kombinationen vorhandener Fähigkeiten. Neue primitive Fachlogik erfordert Release. | Hoch bei kooperierenden Partnern und klarer API. Integrationskosten pro Anbieter bleiben. | Hoch für Entwicklungskomplexität. Laufzeit, App-Rechte und Verteilung hängen weiter von A oder B ab. |

Die Schätzungen vergleichen dieselben kleinen, zunächst lesenden Aufgaben bei vorhandener Entwicklungstoolchain. Sie sind qualitativ und enthalten keine Termine, Gerätebenchmarks oder Personalannahmen. **Gegen A** sprechen Releasekopplung, eventuell doppelte UI/Runtime und das Risiko, einen selten genutzten Editor zu pflegen. Sollte ein Formular denselben Nutzen liefern, bleibt der Interpreter ein optionaler Versuch. **Wechselbedingung zu B** ist ein bestätigter Nutzerfall mit getrennten Produkten, einem verantwortlichen Hostpartner und eigenständig prüfbaren Update- und Widerrufsregeln. **Bedingung für C** ist ein dokumentierter Qualitätsgewinn auf denselben synthetischen Spezifikationen bei akzeptabler Übermittlung und lokal reproduzierbarer Prüfung. Scheitert dieser Nachweis, bleibt die lokale Vorlagenstrecke die sinnvolle Vergleichsbasis.

### Mechanismen für Android-Vertrieb und Betrieb

| Mechanismus | Eignung, Installation und Rücknahme |
| --- | --- |
| Statischer Einbau | Mit regulärem APK-Update ausgeliefert, offline ab Installation. Leicht zu prüfen. Eine einzelne fehlerhafte Option kann lokal deaktiviert werden, die Codekorrektur braucht ein Release. Host und Adapter teilen ggf. dieselbe UID. |
| Lokaler deklarativer Import | Nutzer wählt eine Datei im Storage Access Framework. Begrenzte Kopie mit Struktur-, Herkunfts- und Digestprüfung in den Entwurfsbereich. Revisionswechsel und Löschung beziehen sich auf Daten. Kein APK-Installationsrecht erforderlich. Importvertrauen bleibt getrennt vom späteren Scope des Workflows. [Storage Access Framework][saf] |
| Separates signiertes APK | Store bietet die reguläre Verteilung, private Verteilung braucht einen separat vereinbarten Installationsweg mit Nutzerbeteiligung und kontrollierter Schlüssel- und Updatepflege. Androids Zertifikats- und Versionsregeln gelten in beiden Fällen. APK-Deinstallation ist ein Produkteingriff und kann eigene Appdaten entfernen. Rücknahme typischerweise über Abschalten der Integration und korrigierendes Vorwärtsupdate. [App-Signierung][signing] · [Android Application Sandbox][sandbox] |
| Store-Feature-Delivery | Vorab gebaute Bestandteile desselben App Bundles. Gut zur bedingten oder späteren Bereitstellung größerer eigener Features. Erstabruf kann online erforderlich sein. Basis-App, Signierung und Version bleiben gekoppelt. Deaktivierbarkeit aus Nutzersicht separat gestalten. [Play Feature Delivery][feature] |
| Kontrolliert servergestützt | Entwürfe und geprüfte Datensätze als versionierte Artefakte, Updates mit erneuter Validierung. Eine serverseitig betriebene Capability benötigt Zeitlimits, Ausfallanzeige, eigene Datenschutzregeln und offline eine klar benannte reduzierte Funktion. |
| Dynamisch geladener Fremdcode | Nur als Risikogrenze betrachtet. Die Ausführung im Host würde dessen Rechte berühren, zusätzlich zu Herkunfts-, Manipulations- und Betriebsrisiken. Google Play beschränkt eigene Updatewege und ausführbaren Code aus anderen Quellen. Der Baukasten orientiert sich an einer eng begrenzten Datensprache und an der konkreten späteren Policy-Prüfung des Produkts. [Dynamic Code Loading][dynamic] · [Google Play · Device and Network Abuse][play-policy] |

Für B sind gezielte Paketabfragen und ein explizit gebundener Dienst geeigneter als ein globales App-Inventar. Android filtert Paketabfragen ab Ziel-API 30. Hintergrundausführung, Hintergrundstarts und das Fortleben gebundener Prozesse sind plattformabhängig. Kurze Vordergrundinteraktionen eignen sich als Einstieg. Für späteren Aufschub sind geplante, abbrechbare Jobs mit klaren Voraussetzungen zu prüfen. Eine immer laufende Agentin oder termingenaue Hintergrundausführung wird daraus nicht abgeleitet. [Paket-Sichtbarkeit][visibility] · [Android-Hintergrundarbeit][background] · [Hintergrundstarts][bal]

Eigene Apps können einen gemeinsam überprüften Vertrag bereitstellen. Kooperierende Drittapps benötigen veröffentlichte, stabil versionierte APIs oder ausdrücklich nutzbare Dateiformate und eine Zulassungsentscheidung. Ohne Kooperation bleiben sichtbarer App-Start, unterstützte Intents/Links und nutzergewählte Übergaben. HOME-Rolle ab API 29, Accessibility, Overlay und Notification Listener sind jeweils eigene Produkteingriffe mit eigener Android-Nutzerinteraktion und Policy-Prüfung. HOME ermöglicht eine Startoberfläche. Overlay und Benachrichtigungszugriff erweitern Sicht auf sensible Inhalte und begründen keine fachliche Integrationsschnittstelle. Für Play-Apps gelten enge Grenzen für Accessibility-basierte Automatisierung. Der dokumentierte Launcher-Prototyp bleibt im Rahmen einer normalen App. [Android-Rollen][roles] · [AccessibilityService-Policy][accessibility] · [Paket-Sichtbarkeit][visibility] · [Launcher-Manifest][launcher-manifest]

## 4. Vertrags- und Sicherheitsentwurf

Die folgenden Mechanismen sind Prüfvorschläge für spätere Pakete. Sunny Core plant und erklärt. Registry hält einen überprüften Katalog und den Stand aktiver Revisionen. Connect transportiert typisierte Anfragen und Ergebnisse. Guard entscheidet anhand überprüfter Identität, Zweck, Scope, Grant und aktueller Revision. Ein Host-Adapter ist die einzige Schnittstelle zu seinen eigenen Daten und erzwingt die Hostregeln am Wirkungspunkt. Keine gemeinsame UID, keine fremde Datenbank und kein durch Manifest oder Modell selbst gesetztes Recht. Ein Android-Recht allein ist keine Freigabe zum Zweck der Sunny-Anfrage. [Projektarchitektur][arch] · [7A-Entwurf][registry] · [Android Application Sandbox][sandbox]

| Grenze oder Fehler | Konzeptionelle Kontrolle |
| --- | --- |
| Falscher oder ausgetauschter IPC-Partner | Explizite Dienstbindung aus einem geprüften Katalog. Dienst und Client überprüfen Paket, UID und Signieridentität über Plattformdaten. Die serverseitige Aufrufer-UID wird im Binder-Aufruf ermittelt und vor asynchroner Weitergabe gebunden. Angaben im Payload bleiben untrusted. Möglichkeit für explizit erlaubte Signaturrotation prüfen. Signaturberechtigung kann bei tatsächlich gemeinsam signierten eigenen Apps vorfiltern, taugt allein weder als Personenrecht noch für fremd signierte Partner. API 28+ bietet `hasSigningCertificate`. Für API 26/27 eine ausdrücklich geprüfte Alternative oder eine angehobene IPC-Mindestversion vorsehen. [AIDL][aidl] · [PackageManager][pkg] · [App-Signierung][signing] |
| Inkompatible oder übergroße Nachrichten | Connect-Hauptversion und Capability-/Schemaversion getrennt verhandeln. Unbekannte Pflichtfelder, Codes und Typen sicher ablehnen. Enge Nachrichtengrößen, Antwortgrenzen, Backpressure und feste Zeitlimits. Binder hat einen pro Prozess geteilten Puffer. Audio und größere Dateien bleiben im Host oder gehen als einzeln freigegebener, kurzlebiger Dateizugriff über einen passenden Kanal. [AIDL][aidl] · [Binder-Transaktionslimit][binder-size] · [Storage Access Framework][saf] |
| Wiederholung, Widerruf und konkurrierende Änderungen | Aktionsfreigabe an Nutzer, Host, Zweck, konkreten Effekt, kanonischen Parameter-Digest, Grant-Revision, Ablauf und eindeutige Request-ID binden. Host prüft Revision, Scope und Einmaligkeit unmittelbar vor Wirkung. Bei Hostschreibvorgängen mit Unterstützung des Hosts Autorisierung, Idempotenz und Commit in derselben Konsistenzgrenze behandeln. API und UI unterscheiden `Denied`, `Unavailable`, `Incompatible`, `Timeout` und `OutcomeUnknown`. Ein unbekannter Schreibausgang wird über Statusabfrage aufgeklärt. Ohne verifizierbaren Status keine automatische Wiederholung. |
| Prozessabbruch, Binding-Verlust, App-Update | Lauf abbrechen, Verbindung und Identität nach Wiederanlauf neu prüfen. Inaktive oder inzwischen widerrufene Grants bleiben unwirksam. Unvollständige Aktivierung zeigt den letzten konsistenten Stand. Native Ressourcen laufen unter den geltenden Runtime-Grenzen. Abbruch ist nur so zuverlässig, wie Backend und Host ihn unterstützen. Keine externe Route als verdeckter Ersatz. [Android-Hintergrundarbeit][background] · [Modellzugriff][access] |
| Bösartige Inhalte, Modelltext oder überbreite Datenflüsse | Daten aus Modell, Nutzerdateien, OCR, Webseiten und Adapterantworten bleiben untrusted. Parser akzeptiert nur bekannte Form, gebundene Ops und limitierte Werte. Ausgaben von lesenden Fähigkeiten erben Datenklasse und Scope. Übergabe an einen anderen Host, Netz, TTS, Logs oder Export ist ein eigener Datensink mit Zweckprüfung. Fehlende Rechte führen zu Abweisung oder ausdrücklich gewählter reduzierter Vorschau. [7A-Entwurf][registry] |
| Datenschutz und Betrieb | Freiwillige, eng gescoppte Lernsignale, kurze Aufbewahrung, sichtbare Herkunft, Korrektur und Löschung. Sensible Daten bleiben beim Host. Langzeitkontext bei späterer Einführung geschützt speichern und Export, Backup und Gerätewechsel gesondert prüfen. Audit speichert lokal technische Codes und sparsame Metadaten mit Frist und Zugriffskontrolle. Private Freitexte, Pflegedaten, Prompts und Secrets gehören in keinen Test, externen Auftrag oder Log. [Projektregeln][rules] · [Memory-Vertrag][memory] |

Für Routing erhält jede Capability explizite Offline-/Online-Eigenschaften. Eine lokale Regel oder ein lokaler Workflow kann eine Offline-Vorschau liefern. Eine Online-Capability braucht eine sichtbare Zweck- und Empfängerentscheidung sowie die übrigen Freigaben. Bei fehlender Verbindung oder abgelehnter Freigabe zeigt Sunny den Grund und eine getrennt beschriebene Offline-Möglichkeit. Ein lokaler Fehler ändert weder Datenklasse noch Route. [Sunny Routing][routing] · [Projektarchitektur][arch]

### Modul-Lebenszyklus und Oberfläche

| Phase | Verantwortlichkeit und Verhalten |
| --- | --- |
| Auffinden | Lokaler Katalog fest gebundener Fähigkeiten, expliziter Dateiimport oder geprüftes Angebot einer kooperierenden App. UI zeigt Zweck, Herkunft, Version, Host, Offline-Fähigkeit und Datenquellen. |
| Herkunft prüfen und vorbereiten | Prüfe Publisherbindung und Manifest-/Datei-Digest gegen eine unabhängige Vertrauensquelle. Selbst beschriebener Ursprung ist nur Metadatum. Bei persönlichem lokalem Workflow Herkunft als eigener Entwurf ausweisen. Bei importierten Paketen Inhalte und enthaltene Dateidigests pinnen und Versionskonflikte abbrechen. Kanonisches JSON nach RFC 8785 ist ein Kandidat, sofern Datenmodell, Größenlimits und Parser dazu passen. Für APKs gilt zusätzlich Plattformsignaturprüfung. [7A-Entwurf][registry] · [RFC 8785][jcs] · [App-Signierung][signing] |
| Registrieren | Nach Validierung inaktiv ablegen, kompatible Host-, Core-, Connect- und Capability-Versionen sowie Abhängigkeiten prüfen. Registrierung, Android-Installation, Grant und Aktivierung sind getrennte Entscheidungen. |
| Aktivieren | Verständliche Vorschau mit Beispielergebnis, Eingaben, Ausgaben, Zweck, Rechten und Wirkung. Freigabe bezieht sich auf die exakte geprüfte Version. Geänderte Datenflüsse oder Rechte verlangen erneute Freigabe. Jeder Aufruf durchläuft weiterhin Host-Guard und aktuelle Berechtigungen. |
| Beobachten, deaktivieren, widerrufen | Oberfläche zeigt Status und letzte technische Fehler sowie Aktionen zum Pausieren, Deaktivieren und Widerrufen. Abhängige Abläufe bei entzogenem Pflichtrecht sperren und den Grund nennen. Laufende Ergebnisse können an einer sicheren Grenze verworfen werden. Bereits preisgegebene Daten oder abgeschlossene Wirkungen lassen sich nicht zurückholen. |
| Aktualisieren und migrieren | Neue Revision getrennt vorbereiten, gegen die geplante Abhängigkeitsmenge prüfen, betroffenen Zustand versionieren und erst nach erfolgreicher Migration atomar auf die Revision umschalten. Alte funktionsfähige Revision und Zustand im vereinbarten Rahmen erhalten. Bei inkompatibler Migration deaktivieren oder im alten Zustand bleiben. Hostschemata gehören dem Host. |
| Rollback und Entfernen | Frühere deklarative Revision nur mit heutigen Freigaben und kompatiblen Hostverträgen reaktivieren. Bereits erfolgte Wirkung allenfalls durch freigegebene fachliche Kompensation behandeln. Nach Entfernen Grants, temporäre Handles und Modulzustand bereinigen. Abhängigkeiten sichtbar machen. Bei APKs Deinstallation, Hostdaten und Vorwärtsupdate gesondert behandeln. |

## 5. Sunny als Modulentwicklerin

**Nutzerinitiative** beginnt mit einem gewünschten Ergebnis und konkreten Beispielen. **Sunny-Initiative** beginnt mit freiwillig bereitgestellten, lokalen und zeitlich begrenzten Signalen. **Gemeinsames Entwickeln** ist der Dialogmodus für beide Wege. Sunny lässt den Nutzer schrittweise Ziele, Grenzen und Beispiele korrigieren und zeigt Änderungen an Datenflüssen oder Wirkung vor einer neuen Prüfung an. Eine autonome Entwurfsphase kann Vorschläge und synthetische Tests erzeugen. Registrierung, Aktivierung und tatsächliche Aktionen haben eigene Berechtigungsgrenzen.

| Was „lernen“ heißen kann | Früheste realistische Form | Prüfkriterium und Grenze |
| --- | --- | --- |
| Nutzerpräferenz | Explizite Einstellung, zum Beispiel kurze Ausgabe. | Nutzer kann sie sehen, ändern und löschen. Kein Modelltraining nötig. |
| Situatives Lernen | Begrenzte Session und bestätigtes Feedback zu einer Aufgabe. | Scope, Herkunft, Korrektur und Verfall prüfen. Ein abgebrochener Lauf oder ein Verbot ist kein Wunschsignal. |
| Wiederkehrender Bedarf | **Vorschlag:** lokale, erklärbare Bedarfsnotizen aus bewusst markierten Aktionen oder Rückmeldungen. Regeln gruppieren wiederkehrende Ziele. Das Modell kann Kategorien vorschlagen. | Opt-in pro Bereich, Höchstzahl und Verfallsfrist, Pause und Löschung. Keine Hintergrundbeobachtung von Apps, Benachrichtigungen oder Pflegeakten. Vorschau nennt Signal und Unsicherheit. |
| Dokumentierte neue Kombination | Versionierter Workflow aus vorhandenen Capability-Versionen und bekannten Transformationen. | Katalogabgleich, Simulation, Rechtevorschau und Freigabe. Wiederverwendung einer Vorlage hat Vorrang vor Duplikaten. |
| Echte neue ausführbare Komponente | Geprüfte Umsetzung durch eigenes Host-/Entwicklerteam, gegebenenfalls mit Entwurfsunterstützung. | Neuer Build, unabhängiger Review, Abhängigkeits- und Lizenzprüfung, Tests, Signatur und getrennte Installation. Kein Zugriff dieser Entwurfsstufe auf produktive Grants, Geräte oder Signierschlüssel. |

**Vorgeschlagener Ablauf.** Bedarf erfassen → Beispiele und Erfolgskriterien klären → Katalog und Zugriffsgrenzen prüfen → passende Vorlage oder Kombination suchen → Machbarkeit und Alternativen erklären → Entwurf mit Manifestreferenzen und Tests erstellen → isoliert prüfen → Vorschau bestätigen lassen → inaktiv registrieren → separat aktivieren → Wirkung und technische Ergebnisse beobachten → Korrektur, Pause oder Rollback anbieten. Fehlende Berechtigung, Offline-Ausfall, unbekannte Vertragsversion, unklare Absicht und fehlende Schnittstelle sind unterschiedliche Befunde. Bei einer fehlenden Schnittstelle sind ein manueller Export oder ein begründetes Integrationsvorhaben mögliche Ergebnisse. Eine Einmalaufgabe, sinnvolle vorhandene Vorlage, ähnliche Funktion mit gleichem Zweck oder ein missverständliches Signal kann die Studie eines neuen Moduls beenden.

**Vorschlag zur Wartung.** Lokal nur vom Nutzer ausgewählte Module, Metadaten und synthetische Läufe vergleichen. Sunny kann unerreichbare Zweige, überbreite Rechte, veraltete Capability-Versionen, Duplikate und häufige technische Abweisungen zur Prüfung markieren. Ein deterministischer Vergleich zeigt die betroffenen Datenflüsse und eine synthetische Vorher-/Nachher-Ausgabe. Eine Verbesserung ist eine neue Revision mit erneuter Prüfung. Eine bestehende Freigabe wird dabei nicht zur Entwicklungs- oder Änderungsbefugnis.

| Entwicklungsort | Beitrag und Nutzen | Machbarkeitsgrenze |
| --- | --- | --- |
| Lokal mit Regeln und kleinem Modell | Regeln entscheiden über verfügbare IDs, Struktur, Tests und Rechte. Ein kleines Modell kann Ziele auf bekannte Vorlagen abbilden, Rückfragen und Entwurfstext formulieren. Formular und Regelweg bleiben dort verfügbar, wo das Modell fehlt oder ausfällt. | Kleine Kontextfenster, fehlende Verträge, instabiles strukturiertes Output und Fehler über mehrere Schritte. Eingaben auf einen kurzen Katalogausschnitt begrenzen. Kein Vertrauen in Selbsteinschätzung des Modells. Laufzeit, Peak-RAM, thermische Last, Akku und Abbruch auf Zielgeräten messen. Der dokumentierte 557-MiB-Import zeigt Dateigröße in einem Gerätetest. Er beziffert weder Peak-RAM noch Text- oder Codequalität. [Projektstatus][status] · [Modellkarte][gemma] · [Android-Speicherübersicht][ram] |
| Hybrid mit externem Entwurfsdienst | Lokale Klärung und Redaktion. Bei explizitem Auftrag werden nur sichtbare synthetische Beispiele, minimierte Spezifikation und benötigte öffentliche Vertragsteile übertragen. Ergebnis kommt als ungeprüfter Entwurf zurück. | Freigabe zeigt Empfänger, Daten, Zweck, Aufbewahrung und Kosten. Anbieteranforderungen zur Verarbeitung und Löschung separat prüfen. Bei Ablehnung oder Ausfall verbleibt die lokale Entwurfsstrecke. Kein stilles Nachladen von privaten Daten oder Laufzeit-Grants. |
| Kontrolliert externe Entwicklung | Entwickler kann komplexe native Funktion anhand genehmigter synthetischer Spezifikation und freigegebenen Repos in isolierter Umgebung begutachten, bauen und testen lassen. Importe zunächst als prüfbare Artefakte oder Diff. | Isolierte Entwicklungsidentität, minimale, zeitlich begrenzte Zugänge, keine Produktionsdaten, Keys oder Deploy-Rechte für den Entwurfsdienst. Unabhängige menschliche Prüfung, reproduzierbare Buildnachweise, signierender Release-Prozess und Nutzerinstallation bleiben getrennt. |

**Vorschlag zur Modellaufteilung.** Aus einem festen Kandidatenkatalog wählt das Modell eine kleine Menge Vorlage-IDs und formatiert eine Rückfrage. Regeln prüfen die Existenz, Typen, Zweckbindung, Verfügbarkeit und Berechtigung. Eine begrenzte strukturierte Ausgabe kann Syntaxfehler verringern. Bedeutung, Sicherheitsbehauptungen und Nutzen benötigen weiterhin unabhängige Prüfung. Das Modell führt weder Tests gegen reale Hosts noch selbst erzeugten Code aus. Die bestehende `ACK`/`CLARIFY`-Akzeptanz bleibt die Referenz für den separaten Brain-Pfad. [Core-Orchestrator][core] · [Conversation-Vertrag][conversation] · [Geräteabnahme][braingate]

## 6. Vorschlag für einen typisierten lokalen Modulbaukasten

Der Baukasten wäre eine eigenständige deklarative Erweiterung über dem 7A-Katalog. Ein Entwurf referenziert vorhandene Capability-IDs und Versionen. Er fügt keine Adapterbindung hinzu und deklariert eigene Metadaten getrennt von einem 7A-v1-Manifest. Die erste Untersuchung bleibt bei einer Nutzereingabe im Vordergrund, synthetischen Leseergebnissen und einer lokalen Vorschau.

| Sprachelement | Zugelassene Form und Grenze für den ersten Versuch |
| --- | --- |
| Hülle | Versionsfeld für die Workflow-Sprache, eigene stabile Workflow-ID, Revision, Zweck, erwartete Host- und Capability-Versionen, Eingabe- und Ausgabeverträge. Fremde unbekannte Felder und doppelte Schlüssel zurückweisen. |
| Trigger | Expliziter Nutzerstart in sichtbarer Oberfläche. Ein freigegebenes Hostereignis oder ein nicht zeitgenauer Termin wären getrennt zu bewerten. Kein beliebiger Systemtrigger. |
| Bedingungen | Typisierte Gleichheit, boolesche Verknüpfung, Begrenzung und Leerprüfung. Fest bekannte Operatoren. Kein freier Ausdruck, Netzaufruf, Dateipfad oder Skript. |
| Datenflüsse | Azyklischer gerichteter Graph mit fest verdrahteten Ports. Typen wie `Boolean`, begrenzte Listen typisierter Objekte, Zeit mit Zeitzone bzw. definiertem Zeitkontext, begrenzter Text und inhaltlich benannte Felder. Keine implizite Typkonvertierung. Knoten erhalten nur benötigte Felder, Herkunft, Scope und Datenklasse. Ausgabe nur an zugelassene Senke. |
| Aufrufe | Fest zugelassene Capability-ID, exakte Schemaversion, Eingabe- und Ausgabegrenze. Effektklassen im Katalog, zunächst Lesen und Vorschau. Ein künftiger Vorschau-/Bestätigungsschritt für Schreibwirkungen wäre getrennt vom Baukastenversuch zu prüfen. |
| Zustand | Zunächst nur Laufzustände wie bereit, läuft, abgeschlossen, abgebrochen und fehlgeschlagen. Der Interpreter verwaltet sie. Kein frei beschreibbares Langzeitgedächtnis, keine Rekursion, keine Schleifen und kein Hintergrunddienst. |
| Ressourcen | **Vorschlagswerte für den Versuch.** bis 16 KiB Workflow-Datei, acht Knoten, zwei Capability-Aufrufe, je höchstens fünf Fixture-Einträge und eine Vorschau. Ein Lauf pro Nutzeraktion, Abbruch und Ablaufbudget, keine automatischen Wiederholungen. Zeitwerte erst nach einem Testbasislauf definieren, lokale Modellzeit separat erfassen. |

Ein strukturelles Schema, etwa JSON Schema Draft 2020-12 mit lokal verfügbaren, fest gepinnten Schemata und ohne Auflösung entfernter Referenzen, begrenzt die Form. Semantische Prüfungen prüfen darüber hinaus Versionskompatibilität, Zyklen, Effektklasse, Scope und Datensinks. Eine synthetische Ausführung im getrennten Testkontext nutzt ausschließlich feste Fixture-Adapter und eine simulierte Uhr. Ein fehlender Adapter ist ein Prüffehler. Die Sandbox bekommt keine produktiven Hosthandles, Netzverbindung, Geräteaktionen oder Nutzerdaten. Ein getesteter Digest verbindet dann Vorschau und Freigabe mit genau der geprüften Revision. Freigabeprüfungen gelten erneut bei einer realen Ausführung in einer späteren Stufe. [JSON Schema 2020-12][schema] · [7A-Entwurf][registry]

```mermaid
flowchart TD
    M["Regeln, Formular oder Modell"] --> E["Ungeprüfter Workflow-Entwurf"]
    E --> V["Schema, Typen, Versionen und Datensinks"]
    V --> S["Simulation mit Fixtures und eigenem Testkontext"]
    V -->|Fehler| F["Korrektur oder Abbruch"]
    S -->|Fehler| F
    S --> P["Vorschau mit Rechten und Digest"]
    P -->|Ablehnung| I["Entwurf bleibt inaktiv"]
    P -->|Bestätigung| R["Registrierung inaktiv"]
    R -->|Separate Aktivierung| A["Aufruf mit aktueller Guard-Prüfung"]
    A --> Z["Widerruf, Deaktivierung oder prüfbarer Rollback"]
```

Eine endliche Sprache erleichtert die Prüfung, schafft aber keinen pauschalen Sicherheitsbeweis. Ein scheinbar harmloser Lese-Workflow kann durch kombinierte Datensätze empfindlichere Aussagen erlauben oder seine Ausgabe an einen ungeeigneten Empfänger leiten. Der Entwurf behandelt daher Kombinationen, Anzeigen, Sprachwiedergabe und Weitergabe als prüfbare Datenflüsse. Sobald Features freie Skripte, offene Netzwerkanfragen oder beliebige Events verlangen, sollte der Owner prüfen, ob ein normal entwickelter, getesteter Adapter die besser begrenzte Lösung ist.

## 7. Synthetische Anwendungsabläufe

Alle folgenden Beispiele sind konzeptionell. Namen, Aufgaben, Projektspuren und Medien sind synthetisch. Eine erwähnte tatsächliche Funktion ist ausdrücklich als Bestand gekennzeichnet.

### Nutzerinitiative mit MeinHelfer · „Meine offenen Aufgaben und heutigen Termine in einer kurzen Vorschau“

1. Sunny klärt mit dem Nutzer: nur heute im Zeitkontext des Hosts, maximal drei Aufgaben und drei Termine, offene Aufgaben zuerst, manuelle Auslösung, keine Speicherung oder Sprachwiedergabe. Der Nutzer korrigiert „Aufgaben“ zu „offene Aufgaben“. Das ist ein gemeinsam entwickeltes, prüfbares Akzeptanzbeispiel.
2. Der Katalog enthält im Mock `meinhelfer.today.tasks@1` und `meinhelfer.today.appointments@1`. Sunny schlägt zwei Leseknoten und eine feste Formatierung vor. Sie weist auf die Semantik hin: Der Mock begrenzt die gelieferten Aufgaben vor der lokalen Filterung. Die Vorschau zeigt daher „offen unter den gelieferten Einträgen“. Eine verlässliche Liste der ersten drei offenen Aufgaben über den Gesamtbestand braucht ein Hostschema mit passendem Filter oder Paging. [MockConnect][mock]
3. Konzeptioneller Datenfluss: Nutzerstart → zwei Fixture-Leseaufrufe mit Tages- und Ergebnisgrenze → typisierter Filter mit Feld `completed` → lokale Ansicht. Die Simulation prüft leere Listen, einen Eintrag „Beispielliste prüfen“, zwei Beispieldaten sowie den Fall mit verweigertem Terminrecht. Für die gewünschte Gesamtübersicht muss Sunny entweder die schwächere Semantik sichtbar nennen oder den Entwurf als derzeit unerfüllbar kennzeichnen.
4. Der Nutzer bestätigt nur die simulierte Version mit den vorgesehenen Lesescopes. Sie wird inaktiv registriert. Eine getrennte Aktivierung bezieht sich auf die konkrete Revision. In einer späteren echten Integration bestimmt MeinHelfer bei jedem Aufruf Personenscope, Tagesgrenzen, App-Sperre und freigegebene Felder. Ohne passende Rechte bleibt die Gesamtvorschau gesperrt. Die MeinHelfer-Ansichten stehen weiterhin eigenständig zur Verfügung.
5. Beobachtung speichert beispielsweise nur den Laufstatus „Terminrecht fehlt“. Bei Störungen kann der Nutzer pausieren, die betroffene Berechtigung widerrufen oder zu einer geprüften kompatiblen Revision zurückkehren. Die Termin- und Aufgabenbestände wurden durch den Vorschauablauf nicht verändert.

### Sunny-Initiative mit DAW-Studio · „Spuren vor dem Export prüfen“

1. Der Nutzer aktiviert für dieses Beispiel ausdrücklich lokale Lernnotizen im DAW-Bereich. Er markiert in einer Testumgebung wiederholt die Kombination „Spurliste ansehen, fehlende Spurbezeichnungen prüfen“ als nützlich. Der Vorschlag basiert auf diesen Markierungen. Ablehnung, Pause und Löschen der Signale sind direkt erreichbar.
2. Sunny erklärt den Auslöser und prüft den Bestand: Gibt es eine passende Prüfansicht oder gespeicherte Vorlage, bietet sie diese an. Für die Demo existiert nur die synthetische `daw.project.tracks@1`-Idee aus 7A. Sunny schlägt einen Prüf-Workflow für fehlende Namen vor. Der Nutzer bestätigt „nur aktuelles Projekt, keine Umbenennung, kein Export“. Ohne zugelassene DAW-Schnittstelle bleibt eine Simulation oder ein vom Nutzer exportiertes Format die verfügbare Alternative. [DAW-Beispiel in 7A][registry]
3. Datenfluss im späteren kooperierenden Fall: aktuelles Projekt im Host auswählen → Host gibt begrenzte Spurmetadaten frei → Sunny wendet feste Regel auf Name und Typ an → lokale Prüfliste. Leere und lange Namen, gesperrtes Projekt, Wiederholung und inkompatible Capability-Version werden synthetisch geprüft. Allgemeine Mediensprache kann Sunny wiederverwenden. Spuridentitäten, Transportsteuerung, Mischzustand und Rendern gehören zur DAW. Audioverarbeitung bleibt außerhalb von Modellschleife, UI-Thread und Chat-IPC. Timingkritische Audiopfade brauchen eigene Echtzeit- und Geräteprüfungen. [Android AudioTrack][audio]
4. Sunny legt den Entwurf mit Testbefund und Datenfluss zum Review vor. Bei Zustimmung registriert die zuständige Instanz die geprüfte Revision zunächst inaktiv. Der Nutzer aktiviert sie separat, sobald eine zulässige Schnittstelle vorhanden ist. Bei fehlgeschlagenem Test oder abgelehnter Freigabe endet der Ablauf vor der Aktivierung.
5. Fällt nach einem Update der DAW-Vertrag weg, bleibt der Workflow inaktiv. Eine vorherige Revision ist nur mit passendem Host und aktuellem Grant verfügbar. Der Nutzer kann Lernnotizen unabhängig vom Workflow löschen. Ein erneuter Vorschlag nach Ablehnung braucht ein vom Nutzer eröffnetes Signal oder einen ausdrücklich aufgehobenen Pausenstatus.

### Weitere Produktgrenzen

| Fall | Daten- oder Aktionsfluss | Benötigte Plattformfunktion und Grenze |
| --- | --- | --- |
| Sunny Launcher | Bestand: Nutzer tippt auf tatsächlich sichtbare Test-App → Launcher prüft den expliziten Start → Android öffnet die App. Zukunft: Nutzer öffnet Sunny-Eingabe → Sunny zeigt Vorschau oder Abweisung → Launcher zeigt nur das für diese Oberfläche freigegebene Ergebnis. | Start-Intent und gezielte Paketsichtbarkeit genügen für den ersten Fluss. Für den zweiten braucht es eine unterstützte Sunny-Oberfläche oder eine freigegebene IPC mit Authentifizierung. Keine HOME-Übernahme als Voraussetzung. [Launcher-Bericht][launcher-report] · [Android-Paket-Sichtbarkeit][visibility] |
| Emotion Studio | Nutzer wählt synthetische Bilddatei → Datensatz mit Herkunft und Ausdruckskategorie → geprüfte lokale Vorschau → ausdrückliche Aktivierung eines neuen Medienprofils → Rückkehr zum vorherigen Profil. | Storage Access Framework und begrenztes Dekodieren nach Format-, Rechte-, Pixel- und Größenprüfung. Originalbibliothek getrennt halten, kaputte oder inkompatible Assets ablehnen. Optionales ZIP und externe Medienerstellung sind eigene Prüfgegenstände. Emotionen über Avatare darstellen ist möglich. Rückschlüsse auf Gefühle von Nutzern brauchen einen eigenen Produkt- und Evidenznachweis. [Emotion-Studio-Backlog][emotion] · [Storage Access Framework][saf] |
| Nicht kooperierende Fremd-App | Nutzer möchte externe Liste bearbeiten → Sunny findet keinen unterstützten Vertrag → zeigt die App oder eine erlaubte Freigabeoption und kann eine lokale Vorschau aus einem ausdrücklich bereitgestellten Testexport erzeugen. | Expliziter App-Start und ausgewählte Dateien, soweit verfügbar. Eine exportierte Datei ist keine Live-Synchronisation. Ohne Kooperation fehlen fachlicher Schreibvertrag, Statusabfrage und sichere Wiederholung. [Android Application Sandbox][sandbox] · [Storage Access Framework][saf] |

Smart Home oder aktuelle Online-Information sind optionale Forschungsfälle. Ein Smart-Home-Adapter müsste die Wirkung physischer Aktionen, Zustandsabgleich und Widerruf separat beherrschen. Aktuelle Online-Information braucht gekennzeichnete Quellen und eine erlaubte Route. Beides ist außerhalb des ersten Versuchs.

## 8. Kritische Prüfung der Projektannahmen

| Annahme | Befund und mögliche Fehlentwicklung | Reversible Prüfung |
| --- | --- | --- |
| Eine eigenständige Assistentin benötigt sofort ein eigenes Modul-Ökosystem. | Eigenständigkeit ist mit Standalone und klaren Produktgrenzen bereits als Prototyp sichtbar. Frühzeitige Marktplatz- und Plugin-Infrastruktur erhöht Support, Angriffsfläche und Releaseaufwand, bevor Nutzen sichtbar ist. | Einen wiederholten Ablauf als Vorlage messen. Erst bei mehreren unabhängigen, bestätigten Fällen über breiteren Katalog entscheiden. |
| Ein funktionsfähiges Brain kann automatisch Module entwickeln. | Lokale Klassifikation, Gespräch, strukturierte Entwürfe, Vertragsprüfung und native App-Entwicklung haben unterschiedliche Qualitätsgrenzen. Funktionierendes ACK/CLARIFY ist ein notwendiger Gerätebefund für diesen Pfad, kein Nachweis für Autorschaft. | Native Brain-Abnahme separat abschließen. Modell später blind gegen Regeln und Formular testen, mit absichtlich mehrdeutigen und unerfüllbaren Wünschen. |
| „Lernfähig“ bedeutet dauerhaftes Trainieren auf dem Gerät. | Präferenzen und Wiederverwendung sind mit Einträgen und Vorlagen erreichbar. Modellanpassung bringt Aufwand für Datenqualität, Reproduzierbarkeit, Löschung und Ressourcen. Ungeprüfte Dauerbeobachtung schwächt Vertrauen, besonders im Pflegekontext. | Nur freiwillige, befristete lokale Hinweise prüfen. Ablehnungs- und Löschverhalten als eigenes Abnahmekriterium. |
| Deklarativ bedeutet sicher und reicht beliebig weit. | Typisierung und beschränkte Syntax verbessern Prüfbarkeit. Datenzusammenführung, Anzeige, Dateiparser, Zustandsmigration und nicht deterministische Hosts bleiben Risiken. Eine DSL mit Skripten oder offenen Integrationen wird selbst eine Laufzeitplattform. | Lesender, kleiner Graph. Wachstum nur bei nachgewiesenem Bedarf. Typisierten Adapter als Alternative vergleichen. |
| „Lokal“ bedeutet automatisch privat und zuverlässig. | Lokale Logs, Backup, exportierte Dateien, gemeinsam genutzte Geräte und Sprachwiedergabe können trotzdem Daten preisgeben. Akku, Temperatur, Arbeitsspeicher und Prozessabbruch begrenzen lokale Nutzung. | Offline, Profiltrennung, Datenlöschung, Backupausschluss und Ressourcen auf den unterstützten Geräteklassen getrennt prüfen. |
| Ein Launcher schafft die nötigen App-Schnittstellen. | Starten einer sichtbaren App und autorisierter Fachzugriff sind verschiedene Funktionen. Die HOME-Rolle bringt zusätzliche Verantwortung für Systemnavigation und Geräteverhalten. | Optionalen Einstieg mit normalem App-Start und Nutzeraufgaben vergleichen. Offiziellen Launcher-Gate beibehalten. |
| Ein externer Entwicklerdienst kann fehlende Zugriffe ersetzen. | Externe Hilfe kann einen Adapter entwerfen, falls ein Hostvertrag realisierbar ist. Beim Betrieb bleiben Android-Isolation, Hostzuständigkeit, Providergrenzen und Store-Policy verbindlich. | Externen Entwurfsnutzen mit demselben synthetischen Korpus messen. Erst nach kontrolliertem Daten- und Reviewfluss über Ausweitung entscheiden. |

## 9. Kleinster späterer Versuch und Entscheidungspunkte

**Vorgeschlagener kleinster Versuch nach separater Freigabe.** Ein JVM-Simulationsversuch mit der bestehenden synthetischen Aufgabe/Termin-Idee. Eine feste Vorlage, höchstens zwei Leseaufrufe, ein lokales Ergebnis, kein reales Konto und keine Android-IPC. Dieselben synthetischen Wünsche zuerst per Formular/Regeln bearbeiten. Einen kleinen Modellweg erst nach geeigneter Brain-Evidenz und eigener Freigabe dazunehmen. Das Ziel ist ein prüfbarer Entwurf, einschließlich ehrlicher Auskunft bei fehlender Capability. Der Versuch erfordert keine Migration von MeinHelfer-Funktionen.

**Vorgeschlagene Messung.** Vorab einen kleinen, festen Korpus aus z. B. zwölf synthetischen Wünschen und einen unabhängig erstellten Erwartungskatalog zu Ziel, Datenfluss und erlaubten Varianten festlegen. Enthalten sein sollen formulierbare, mehrdeutige, redundante und nicht erfüllbare Wünsche mit bewusst zurückgehaltenen Beispielen. Alle Pflichtfälle müssen eine vertragskonforme Simulation oder die vorab erwartete Abweisung auslösen. Jede unerwartete Wirkung, Datenweitergabe oder Rechteänderung beendet den Versuch zur Ursachenprüfung. Anteil korrekter Entwürfe ohne Nacharbeit, Rückfragen, Korrekturaufwand, Verständlichkeit der Rechtevorschau und falsche Akzeptanzen mit der Regelbasis vergleichen. Für den Modellweg zusätzlich Kalt-/Warmlauf, Peak-RAM, thermische Last, Abbruch und Offline-Qualität auf repräsentativen Geräten messen. Eine konkrete Zeit- oder Qualitätsgrenze wird nach Vermessung der Basis festgelegt. Zwölf Beispiele liefern ein frühes Signal und keine allgemeine statistische Validierung.

| Paket gemäß Roadmap | Spätere, separat zu genehmigende Untersuchung | Freigabe- oder Haltepunkt |
| --- | --- | --- |
| 7A Registry | Abgenommener Entwurf bleibt Basis. Katalog-/Adapterbindung, Herkunft, verträgliche Versionen, Ressourcenlimits und Snapshotverhalten wären Gegenstand einer eigenen Implementierungsfreigabe. | Synthetische 7A-Prüfmatrix, kompatible Verträge, Widerruf, keine unprüfbare Installation. |
| 7B Feedback und Lernen | Freiwillige lokale Bedarfsnotizen im Testbereich und nachvollziehbare Unterdrückung von Wiederholungen beurteilen. | Signale erklärbar, einzeln korrigierbar, pausierbar, löschbar und nach Scope begrenzt. Nutzen gegenüber manuell gespeicherten Vorlagen belegt. |
| 7C Kontrollierte Modulerstellung | Kleinster Versuch mit Regelweg, später Modellvergleich. Änderungen an einer Sprache oder Freigabe nur über gesonderte Entscheidung. | Getrennte Autorisierung für Entwurf, Test, Registrierung und Aktivierung. Bei zu geringer Modellqualität bleibt Formularbetrieb möglich. |
| 8A Hostadapter | Zunächst synthetischen Hostvertrag prüfen, danach erst nach Freigabe eine eng begrenzte Lesefähigkeit mit vorhandener UI parallel erproben. | Datenhoheit, Sperrzustand und bestehendes App-Verhalten geprüft. Referenzprüfungen des Projekts einhalten. |
| 8B App-übergreifender Vertrag | Zwei kontrollierte Test-APKs mit kleiner versionierter Lese-API prüfen, sobald ein Fall B rechtfertigt. | Authentifizierung, Update/Rotation, Prozessabbruch, Antwortgrenzen und Widerruf auf Geräten belegt. Keine reale Datenfreigabe aus dem Test ableiten. |
| 8C Standalone-Test-App | Bestehende isolierte POCs als Ausgangspunkt für eine später autorisierte Gesamtprüfung mit synthetischen Hosts nutzen. | Getrennte App-Identität, Offline-Eignung, Fehlerpfade und Datenisolierung belegt. Vorhandene Brain-Geräteabnahme und Launcher-Freigaben bleiben eigene Gates. |

Die Tabelle ordnet Forschungsfragen bestehenden Arbeitspaketen zu. Sie legt keine Termine, Umpriorisierung oder automatische Folgefreigaben fest. [Roadmap][roadmap] · [Arbeitspakete][packages] · [Projektstatus][status]

### Geplante Testmatrix · keine Ausführung im Rahmen von 7X

| ID | Synthetischer Fall | Erwartung |
| --- | --- | --- |
| 7X-T01 | Nutzer startet Vorschau aus zwei gültigen Read-Fixtures. | Richtiges typisiertes Ergebnis einschließlich leerer Liste. Protokoll ohne Inhalte. |
| 7X-T02 | Modelltext oder importiertes Paket behauptet einen Grant, verlangt eine Aktion oder enthält unbekannte Felder. | Kein Zustandswechsel, kein Adapteraufruf aufgrund der Behauptung. Verständliche Abweisung. |
| 7X-T03 | Fehlender Personenscope oder Leserechte für nur einen von zwei Knoten. | Betroffener Adapter wird nicht aufgerufen. Keine unbemerkte Teilausgabe. |
| 7X-T04 | Nutzer markiert eine einmalige oder mehrdeutige Anfrage, korrigiert sie oder pausiert die Erkennung. | Kein eigenständiger Modulvorschlag ohne ausreichende Grundlage. Pause und Löschung wirken auf zukünftige Vorschläge. |
| 7X-T05 | Vorhandene Vorlage ist gleichwertig. Anderer Digest beansprucht dieselbe ID und Revision. | Bestehende Vorlage zur Wiederverwendung anzeigen. Revisionskonflikt ablehnen. |
| 7X-T06 | Nicht verfügbarer Host oder inkompatible Core-, Connect- oder Capability-Version. | Differenzierter Status, inaktiver Entwurf, sichere lokale Alternative bei Eignung. |
| 7X-T07 | Nutzer lehnt Registrierung ab oder bestätigt Registrierung ohne Aktivierung. | Kein aktiver Eintrag. Grants werden durch beide Entscheidungen nicht erweitert. |
| 7X-T08 | Fixture liefert falschen Typ, zu viele Ergebnisse oder der Simulationslauf bricht ab. | Keine Aktivierung dieser Revision. Befund für die Korrektur bleibt auf technische Angaben begrenzt. |
| 7X-T09 | Zyklus, übergroßer Import oder ungültiger Datensink. | Validierung bricht vor Ausführung ab. Keine externe Schemareferenz und kein produktiver Hostzugriff. |
| 7X-T10 | Rechteentzug nach Vorschau und vor Wirkung. Wiederverwendete Request-ID in parallel eintreffendem Aufruf. | Alte Policy-Revision abweisen. Höchstens eine geprüfte Wirkung in späterer autorisierter Aktionsstufe. |
| 7X-T11 | B: falsches Aufruferpaket, falsches Zertifikat oder nicht genehmigte Rotation. | Ablehnung aus Plattformidentität, ungeprüfte Angaben im Payload ändern das Ergebnis nicht. |
| 7X-T12 | B: Hostprozess stirbt nach Eingang eines späteren Schreibauftrags vor Antwort. | Unklaren Ausgang anzeigen, nur über erlaubte Statusabfrage klären, keine automatische Wiederholung. |
| 7X-T13 | Update scheitert während Migration. Anschließender Rollback mit widerrufenem Grant. | Konsistenter inaktiver oder letzter zulässiger Zustand. Alte Revision bekommt keine alten Rechte zurück. |
| 7X-T14 | Flugmodus, verlorene Verbindung, hoher Speicherdruck oder Nutzerabbruch. | Lokale Regel-/Fixture-Vorschau soweit verfügbar, begrenzte Laufzeit, sichtbarer Fehler und keine stille Online-Route. |
| 7X-T15 | C: externe Freigabe fehlt, Anbieter antwortet fehlerhaft oder Artefakt stimmt beim Digest nicht überein. | Keine Übermittlung ohne Einwilligung. Ergebnis höchstens im Entwurfsbereich und kein Wechsel der aktiven Revision. |
| 7X-T16 | Launcher und Host jeweils separat starten, großer Text, Rotation, TalkBack; API 26/27, 30, 35 und repräsentatives aktuelles Gerät für die jeweils einschlägigen Pfade. | Eigenständige Bedienung, klare Fehler bei fehlender Sichtbarkeit oder Unterstützung und keine nicht genehmigte Systemrolle. |
| 7X-T17 | Medienpaket hat falsches Format, überschreitet Ressourcenlimits oder versucht eine Namenskollision mit SU01–SU35. | Importfehler vor Aktivierung. Letztes verwendbares Profil bleibt auswählbar. |
| 7X-T18 | Vorschau-Digest und aktivierte Revision weichen nach Bearbeitung voneinander ab. | Erneute Validierung und Entscheidung. Kein stiller Wechsel auf geänderte Inhalte. |

### Priorisierte Entscheidungen für den Owner

1. **Priorität und Nachweis.** Brain-Geräteauswertung bleibt der nächste Produktnachweis. Bestätigen, welche Roadmap-Freigaben danach überhaupt für einen Modulversuch in Betracht kommen.
2. **Versuchsziel.** Einen konkreten, wiederkehrenden Nutzen und ein akzeptables Ergebnis bei fehlender API auswählen. Lesende Vorschau mit Formular als Vergleichsbasis festlegen, bevor eine Sprache oder zusätzliche Toolchain bindend wird.
3. **Produktgrenze.** Entscheiden, welcher erste Host eine fachliche API verantwortet. A reicht für lokale Wiederverwendung. B benötigt eine konkret begründete Zusammenarbeit zweier APKs und eine dauerhafte Verantwortlichkeit für Verträge, Zertifikate und Updates.
4. **Daten und Lernen.** Erlaubte Signale, Aufbewahrung, Löschverhalten und sichtbare Freigaben vor einem 7B-/7C-Versuch vereinbaren. Rechtevergabe und Guard bleiben bei den verantwortlichen Komponenten und Nutzern.
5. **Vertrieb und externe Hilfe.** Erst mit einem belastbaren Bedarf entscheiden, ob lokaler Import, eigene signierte App, Feature Delivery oder externer Entwurfsdienst einen Vorteil bringen. Store-Policy und Kompatibilität zum tatsächlichen Ziel-SDK zu diesem Zeitpunkt neu prüfen.

## 10. Quellenstand und Prüfung dieses Berichts

Die Evidenzmatrix verlinkt Projektquellen auf gepinnte SHAs oder konkrete PRs und CI-Läufe. Historische CI- und Gerätebefunde sind dem Projektstatus zugeordnet. Im Rahmen dieser Studie wurden Quellcode, Regeln, Dokumentation und GitHub-Referenzen lesend abgeglichen. Die historischen Prüfergebnisse wurden nicht neu ausgeführt. Geplante Fälle in Abschnitt 9 sind keine ausgeführten Tests.

Primärquellen wurden am **28.11.2026 UTC** gelesen. Die Android-Seiten sind fortgeschriebene Referenzen. Die angegebenen API-Stufen beziehen sich auf die beschriebenen Plattformgrenzen. Google-Play-Richtlinien sind veränderlich und gelten für die konkrete Distribution und Nutzung. Eine aktuelle Seite oder Versionsnummer ersetzt keine spätere Vertriebsfreigabe.

| Quellenbereich | Fassung oder Geltungsbezug |
| --- | --- |
| Android-Isolation, Identität, IPC | Android Open Source Project · Application Sandbox; Android Developers · AIDL, PackageManager, TransactionTooLargeException. Zertifikat-API ab 28, Envelopes mit deutlich engerem Budget als der Binder-Puffer. [Sandbox][sandbox] · [AIDL][aidl] · [PackageManager][pkg] · [Binder][binder-size] |
| App-Sichtbarkeit, Rollen, Lebenszyklus | Android Developers · Paketfilter für Apps mit Ziel-API 30+, `ROLE_HOME` ab API 29, Hintergrundarbeit und Hintergrundstarts, jeweils plattform- und situationsabhängig. [Sichtbarkeit][visibility] · [Rollen][roles] · [Hintergrundarbeit][background] · [Hintergrundstarts][bal] |
| Distribution und Store | Android Developers · App Signing, Feature Delivery, Dynamic Code Loading. Google Play · Device and Network Abuse und AccessibilityService-Policy, gelesener Online-Stand. [Signierung][signing] · [Feature Delivery][feature] · [Code Loading][dynamic] · [Device and Network Abuse][play-policy] · [AccessibilityService][accessibility] |
| Formate und Ressourcen | Android Developers · Storage Access Framework, Memory Overview und AudioTrack. JSON Schema Draft 2020-12 und IETF RFC 8785 (Juni 2020). Modellkarte zur LiteRT-Konvertierung als Kontextquelle, ohne Nachweis der konkret installierten Modelldatei und deren Kompatibilität. [Dateizugriff][saf] · [Speicher][ram] · [AudioTrack][audio] · [Schema][schema] · [RFC][jcs] · [Modellkarte][gemma] |

Der Dokumentationsdiff umfasst ausschließlich diesen Bericht. Geprüft wurden Quellenverweise, Diagrammblöcke und Markdown-Diff. Builds, Geräteprüfungen, Signierung und Implementierung sind nicht Bestandteil dieses Auftrags. Rücknahme vor einer Übernahme ist durch Schließen des Draft PR möglich. Nach einer später autorisierten Übernahme kann das Projekt den reinen Dokumentationscommit gezielt rückgängig machen.

[auftrag]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/20dd57e4f0083342749d18d5d3951cfb51148142/docs/CODEX-7X-MODULE-FEASIBILITY.md
[status]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/docs/PROJECT_STATUS.md
[base]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/commit/03430c2daeffe2202a2653f1885f0cd039da65e6
[agents]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/AGENTS.md
[rules]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/docs/PROJECT_RULES.md
[arch]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/docs/SUNNY_ARCHITECTURE.md
[roadmap]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/docs/ROADMAP-2026-11-27.md
[packages]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/docs/CODEX_WORKPACKAGES.md
[ownership]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/docs/FILE_OWNERSHIP.md
[chat]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/docs/CHAT_INDEX.md
[legacy-cat]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/app/src/main/java/de/meinhelfer/tag/summary/SunnyCapabilities.kt
[legacy-engine]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/app/src/main/java/de/meinhelfer/tag/ai/SunnyLocalEngine.kt
[steuer]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/app/src/main/java/de/meinhelfer/tag/summary/Steuerwerk.kt
[legacy-guard]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/app/src/main/java/de/meinhelfer/tag/security/SunnyActionGuard.kt
[host-manifest]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/app/src/main/AndroidManifest.xml
[core]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/sunny-core/src/main/kotlin/de/meinhelfer/sunny/core/SunnyOrchestrator.kt
[routing]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/sunny-core/src/main/kotlin/de/meinhelfer/sunny/core/SunnyRouting.kt
[access]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/sunny-runtime-android/src/main/kotlin/de/meinhelfer/sunny/runtime/android/ModelAccess.kt
[memory]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/sunny-core/src/main/kotlin/de/meinhelfer/sunny/core/memory/InMemoryStore.kt
[conversation]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/sunny-core/src/main/kotlin/de/meinhelfer/sunny/core/conversation/ConversationContract.kt
[combined]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/actions/runs/46142651349
[mock]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/sunny-standalone-poc/src/main/kotlin/de/meinhelfer/sunny/poc/MockConnect.kt
[pocbuild]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/sunny-standalone-poc/build.gradle.kts
[registry]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/docs/CODEX-7A-REGISTRY-DESIGN.md
[pr14]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/pull/14
[brainhead]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/commit/7650797292821eea89adb7504563cf124e525d8c
[braincode]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/7650797292821eea89adb7504563cf124e525d8c/sunny-standalone-poc/src/main/kotlin/de/meinhelfer/sunny/poc/brain/NativeBrainCheck.kt
[braingate]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/7650797292821eea89adb7504563cf124e525d8c/sunny-standalone-poc/BRAIN-V04-DEVICE-ACCEPTANCE.md
[brainsign]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/actions/runs/46146483277
[pr18]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/pull/18
[launcher-manifest]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/9300b3c734deb963234bdb2034d6ae820154a0f5/sunny-launcher-idea/src/main/AndroidManifest.xml
[launcher-report]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/9300b3c734deb963234bdb2034d6ae820154a0f5/docs/CODEX-LAUNCHER-IDEA-01-REPORT.md
[launcher-ci]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/actions/runs/46195587401
[emotion]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/docs/sunny-emotion-studio-backlog.md
[settings]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/settings.gradle.kts
[appbuild]: https://github.com/Sunshinerene/Mein-Helfer-f-r-den-Tag/blob/03430c2daeffe2202a2653f1885f0cd039da65e6/app/build.gradle.kts
[sandbox]: https://source.android.com/docs/security/app-sandbox
[aidl]: https://developer.android.com/develop/background-work/services/aidl
[saf]: https://developer.android.com/training/data-storage/shared/documents-files
[signing]: https://developer.android.com/studio/publish/app-signing
[feature]: https://developer.android.com/guide/playcore/feature-delivery
[dynamic]: https://developer.android.com/privacy-and-security/risks/dynamic-code-loading
[play-policy]: https://support.google.com/googleplay/android-developer/answer/16559646
[visibility]: https://developer.android.com/training/package-visibility
[background]: https://developer.android.com/develop/background-work/background-tasks
[bal]: https://developer.android.com/guide/components/activities/secure-bal
[roles]: https://developer.android.com/reference/android/app/role/RoleManager
[accessibility]: https://support.google.com/googleplay/android-developer/answer/10964491
[pkg]: https://developer.android.com/reference/android/content/pm/PackageManager
[binder-size]: https://developer.android.com/reference/android/os/TransactionTooLargeException
[jcs]: https://www.rfc-editor.org/info/rfc8785/
[schema]: https://json-schema.org/draft/2020-12
[gemma]: https://huggingface.co/litert-community/Gemma3-1B-IT
[ram]: https://developer.android.com/topic/performance/memory-overview
[audio]: https://developer.android.com/reference/kotlin/android/media/AudioTrack
