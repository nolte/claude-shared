# Standard für End-to-End-Test-Automatisierung

Status: draft

## Kontext

Ein End-to-End-Test (E2E) bedient die echte Benutzeroberfläche eines laufenden Systems und prüft, was die Nutzerin tatsächlich sieht. Der wertvolle, wiederverwendbare Teil der E2E-Arbeit ist nicht der Testcode selbst, sondern die **Disziplin**, die eine Test-Suite vertrauenswürdig hält: Jede Interaktion läuft über ein Page Object, damit Selektoren an einer Stelle liegen; jedes Warten ist an eine Bedingung geknüpft statt an eine feste Pause, damit die Suite nicht flackert; jeder Test hinterlässt eine Screenshot-Spur und ein maschinell erzeugtes Protokoll, damit ein Lauf nachvollziehbar bleibt; jeder Test verweist auf die Anforderung, die er prüft; und die Suite als Ganzes deckt alle Teststufen ab, statt alles in langsame Browser-Tests zu packen. Diese Disziplin ist unabhängig vom Framework. Wegwerfbar ist nur das Stack-Beiwerk: welche Bibliothek den Browser steuert, welches Verzeichnis die Suite hält, welche Domänen-Selektoren und Routen eine App bereitstellt.

Diese Spezifikation regelt diese wiederverwendbare Disziplin. Sie ist der verallgemeinerte Kern einer projektlokalen E2E-Toolchain (kamerplanters Teststrategie `NFR-008` und Selenium-Standard `NFR-008a`), die den Python/Selenium/pytest-Stack einer App fest verdrahtet hatte, dazu ihr deutsches Anforderungs-ID-Schema (`REQ-NNN`), ihre Routen (`/pflanzen/…`) und ihren Entwicklungsserver auf `http://localhost:5173`. Die Portfolio-Form formuliert die Disziplin framework-neutral als bindenden Kern und liefert dann ein konkretes, voll ausgearbeitetes **Referenzprofil** (Selenium + pytest) als Standardvorschlag mit. Ein Projekt, das keinen Stack angibt, bekommt damit einen sofort einsatzbereiten Ausgangspunkt, während ein Projekt auf einem anderen Stack (Playwright, Cypress), ob in Python oder nicht, denselben Kern umsetzt.

Operationalisiert wird sie durch drei Agents und einen Skill:

- `e2e-test-generator` (`distribution: plugin`) — erzeugt das Grundgerüst einer spec-konformen E2E-Suite für ein Feature
- `e2e-test-reviewer` (`distribution: plugin`) — prüft eine bestehende Suite gegen diese Spec und repariert minimal-invasiv
- `e2e-result-reviewer` (`distribution: plugin`) — prüft Screenshots und Protokoll eines Laufs visuell gegen die Anforderungs-Specs
- `test-pyramid-check` (Skill) — auditiert die Teststufen-Vollständigkeit eines Features gegen die Stufen-Taxonomie in `spec/project/test-pyramid-foundation/` und die E2E-Disziplin in dieser Spec

**Verhältnis zu `test-case-derivation`.** Jene Spec schloss E2E-Automatisierungscode-Erzeugung/-Review, Teststufen-Audit und Screenshot-Review bewusst aus dem Plugin aus — mit der Begründung, sie seien „zu stack-gekoppelt" und „bleiben projektlokal". Diese Spec revidiert diese Position. Der einzige genannte Grund war die Stack-Kopplung, und ein framework-neutraler bindender Kern mit der konkreten Bibliothek als bloßem Referenzprofil löst genau das auf: Die Disziplin ist portfolio-weit wiederverwendbar, nur das Profil ist stack-spezifisch. `test-case-derivation` wird im Gleichschritt angepasst, damit sich die beiden Specs nicht widersprechen; die Grenze zwischen ihnen verläuft jetzt entlang der Verantwortung (abstrakte Fälle ableiten vs. sie automatisieren, ihr Ergebnis reviewen und auditieren), nicht entlang „geteilt vs. projektlokal".

Leserschaft: Agent-/Skill-Autoren, die diese Toolchain pflegen; QA-Engineers und Entwickler, die E2E-Suites aufsetzen, reviewen oder auditieren; Reviewer, die prüfen, ob eine Suite flacker­frei, rückverfolgbar und stufen-vollständig ist.

## Ziele

- Die Disziplin einer vertrauenswürdigen E2E-Suite einmal framework-neutral festhalten, als bindenden Kern, den jede Suite eines Konsumenten-Projekts erfüllen muss
- Den Kern auf jedem Browser-Automatisierungs-Stack ausführbar halten, indem die konkrete Bibliothek zu einem austauschbaren Referenzprofil herabgestuft wird statt zur Pflicht
- Ein voll ausgearbeitetes **Selenium-+-pytest**-Referenzprofil als Standardvorschlag mitliefern, damit ein Projekt, das keinen Stack angibt, sofort produktiv ist
- Jede E2E-Suite nachvollziehbar (Screenshot-Checkpoints + maschinelles Protokoll) und rückverfolgbar (jeder Test benennt die geprüfte Anforderung) machen
- Die E2E-Stufe der Verifikation von User-Journeys vorbehalten und das vollständige Stufenmodell samt Taxonomie an `spec/project/test-pyramid-foundation/` delegieren
- Sich an Stack, Pfade, Routen und Sprache des Projekts anpassen, statt eine App vorauszusetzen

## Nicht-Ziele

- Abstrakte, framework-agnostische **Testfälle** aus einem Anforderungsdokument ableiten — das regelt `spec/project/test-case-derivation/` mit dem Agent `test-case-extractor`; diese Spec konsumiert solche Fälle (über ihre TC-IDs), erzeugt sie aber nicht
- Das Unit-/Lint-/Typecheck-Gate ausführen und seine Fehler klassifizieren — das regelt `spec/project/quality-gate/`; diese Spec deckt *Form und Disziplin* der E2E-Stufe ab, nicht das Gate, das die schnellen Stufen in der CI ausführt
- Eine bestimmte Browser-Automatisierungs-Bibliothek vorschreiben: Der Kern ist framework-neutral; Selenium ist das mitgelieferte Referenzprofil, keine Pflicht
- Die Anforderungs-/Spec-Dokumente schreiben oder bearbeiten, auf die eine Suite verweist
- Produktiv-Anwendungscode oder `data-testid`-Hooks in der zu testenden Anwendung erzeugen (die Suite *stützt sich* auf solche Hooks; sie hinzuzufügen ist Anwendungsarbeit). Die Bereitstellung dieser Hooks ist das Provider-seitige Pendant, das `spec/frontend/testability-identifiers/` besitzt
- Die geschäftslesbare **BDD-Szenario-/Spezifikationsebene** (Given-When-Then, Feature-Dateien) autoren, die über diesen Ausführungsmechaniken liegt — besitzt `spec/project/behavior-driven-development/` [R7]; die Steps eines BDD-Szenarios delegieren in die Page Objects, die diese Spec besitzt, statt sie zu wiederholen
- Spezifizieren, wie eine BDD-Step-Definition mit diesen Page Objects integriert wird und von ihnen entkoppelt bleibt (der Verdrahtungs- und Wiederverwendbarkeits-Vertrag): besitzt `spec/project/bdd-page-object-integration/` [R8]; diese Spec besitzt die Page Objects, jene Spec, wie ein BDD-Step sie ohne Rückkopplung konsumiert

## Anforderungen

### Framework-Neutralität

- Die bindenden Anforderungen dieser Spec außerhalb des Referenzprofils, abgesehen von dessen Nennung als Vorgabe, **MÜSSEN [MUST]** gegen Fähigkeiten formuliert sein, die jeder Browser-Automatisierungs-Stack bietet (navigieren, lokalisieren, auf-Bedingung-warten, agieren, Screenshot aufnehmen), und **DÜRFEN NICHT [MUST NOT]** eine konkrete Bibliothek, Sprache oder ein konkretes Runner-Werkzeug benennen
- Ein Konsumenten-Projekt **MUSS [MUST]** angeben, welcher Stack den Kern umsetzt; fehlt die Angabe, **MÜSSEN [MUST]** Konsumenten und die konsumierenden Agents das Selenium-+-pytest-Referenzprofil unten annehmen
- Die Programmiersprache des Projekts entscheidet nicht über den Stack: Ein Python-Projekt **KANN [MAY]** einen anderen Stack als das Referenzprofil verwenden, wenn seine Angabe das festhält
- Jedes konkrete Artefakt, das diese Spec mitliefert (Verzeichnis-Layout, Fixtures, Protokoll-Generator, Beispieltests), gehört zum **Referenzprofil** und **KANN [MAY]** von einem Projekt auf einem anderen Stack vollständig ersetzt werden, solange der bindende Kern weiter gilt

### Teststufen-Vollständigkeit (die Pyramide)

- Das vollständige Stufenmodell und die geschlossene funktionale Stufen-Taxonomie gehören `spec/project/test-pyramid-foundation/`; diese Spec **DARF NICHT [MUST NOT]** sie wiederholen. Die Suite eines Features **MUSS [MUST]** gemäß diesem Fundament stufen-vollständig sein — jedes Verhalten auf der niedrigsten Stufe getestet, die Vertrauen gibt — während diese Spec nur Form und Disziplin der **E2E-Stufe** für Benutzeroberflächen von Anwendungen regelt. Das Booten eines ganzen Betriebssystem-Images ist die andere Realisierung der E2E-Stufe, geregelt durch `spec/project/image-boot-verification/`
- Die **E2E-Stufe** **MUSS [MUST]** der Verifikation von User-Journeys vorbehalten bleiben, nicht für Logik, die eine Stufe tiefer besser getestet ist; das ist die Regel der niedrigsten-Stufe-die-Vertrauen-gibt des Fundaments, an der Spitze angewandt
- Das charakteristische Fehlermuster ist eine **überbevölkerte Spitze**: Einzelflächen-Assertions auf Feldebene (ein Feld ein-/ausgeblendet, ein Button aktiviert/deaktiviert, ein Leerzustand, ein Label, ein i18n-String, eine Validierungsmeldung, ein Berechnungsergebnis) laufen als langsame Browser-Tests statt als schnelle Component-/Unit-Tests. Eine Suite, die in die Hunderte von E2E-Tests abdriftet, ist ein Symptom dafür; jeder solche Test **MUSS [MUST]** auf die niedrigste Stufe gedrückt werden, die Vertrauen gibt, sodass E2E ein schlanker Satz stufenübergreifender Journeys bleibt
- Coverage-Governance (Coverage als Leitlinie statt Ziel, Mutationsscore als stärkeres Signal, keine festen stufenübergreifenden Verhältnisse) gehört dem Fundament; diese Spec **DARF NICHT [MUST NOT]** numerische Coverage-Ziele setzen
- Der Skill `test-pyramid-check` **MUSS [MUST]** die unten definierte **E2E-Stufen-Disziplin** auditieren und pro Feature berichten, ob die E2E-Stufe ihr folgt; seine **Stufen-Vollständigkeits**-Achse (welche Stufen vorhanden, fehlend oder `n/a` sind) ist an `spec/project/test-pyramid-foundation/` [R6] gebunden, das dieses Gebot besitzt, und diese Spec **DARF NICHT [MUST NOT]** es wiederholen

### Isolation, Test-Doubles und Verifikation

- Das System unter Test **MUSS [MUST]** mit seinen eigenen Teilen in echt laufen: seiner Benutzeroberfläche, seinen Services und seinen Datenspeichern. Ein Test **DARF NICHT [MUST NOT]** eines davon doubeln; die eigenen API-Aufrufe der Anwendung im Browser zu beantworten ist ein solches Double, und ein Verhalten, das es braucht, gehört auf die Component-Stufe
- Ein externes System, das das Projekt nicht kontrolliert (ein Zahlungsanbieter, ein Identity-Provider), **KANN [MAY]** an der Systemgrenze gedoubelt werden. Die Suite **MUSS [MUST]** jedes solche Double mit seiner Kategorie aus `spec/project/test-pyramid-foundation/` §„Test-Double-Taxonomie“ benennen und an §„Arrangement-Treue“ jener Spec messen
- Ein Test **MUSS [MUST]** **Zustandsverifikation** bevorzugen: Er prüft den Zustand, den ein Nutzer nach der Journey beobachten kann. **Verhaltensverifikation** (prüfen, welche Aufrufe erfolgten) ist dem Fall vorbehalten, in dem die Interaktion mit einem gedoubelten externen System selbst der Vertrag ist. **Over-Mocking** ist der abzulehnende Geruch: Eine Suite, die Teile des Systems unter Test doubelt oder Aufrufe prüft, wo ein beobachtbares Ergebnis existiert, verifiziert ihren eigenen Aufbau statt des Systems

### Budget für Geschwindigkeit und Determinismus

- Ein einzelner Test dauert erwartungsgemäß in der Größenordnung von Sekunden bis Minuten, eine vollständige Suite in der Größenordnung von Minuten bis zu einigen zehn Minuten pro Browser-Profil. Das ist eine Erwartung, keine Grenze: Eine Suite, die darüber hinauswächst, ist ein Anlass zu prüfen, ob ihre Tests auf eine tiefere Stufe gehören
- Ein Test **MUSS [MUST]** deterministisch sein: Wiederholte Läufe gegen denselben Build liefern dasselbe Ergebnis, unabhängig von Ausführungsreihenfolge oder parallelen Läufen. `spec/project/e2e-test-stability/` verantwortet die Laufzeitregeln, die das erreichen, und ein flaky Test wird gemäß `spec/project/test-pyramid-foundation/` §„Determinismus und Flakiness“ behandelt

### Ausführungsort

- Die Suite **SOLLTE [SHOULD]** nach Zeitplan (nächtlich) oder in einer eigenen Stufe laufen, nicht bei jedem Pull Request, entsprechend der Platzierung langsamer Stufen, die `spec/project/test-pyramid-foundation/` §„CI-Gating-Modell“ festlegt. Ein Projekt **KANN [MAY]** den Merge von Pull Requests davon abhängig machen, wenn sein Risikoprofil die Laufzeit rechtfertigt

### Page-Object-Kapselung

- Jede UI-Interaktion in einem Test **MUSS [MUST]** über ein Page Object laufen; Tests **DÜRFEN NICHT [MUST NOT]** die Element-Suchprimitive des Treibers direkt aufrufen — rohe Locator-Aufrufe leben nur innerhalb von Page Objects
- Page Objects **MÜSSEN [MUST]** sich eine gemeinsame Basis teilen, die die Navigations-, Warte- und Interaktions-Helfer bereitstellt, damit sich ein Test als Absicht liest (öffnen, agieren, prüfen) und nie als rohe Automatisierungs-Mechanik
- Ein Page Object **MUSS [MUST]** Seitenzustand und Interaktionen als benannte Methoden anbieten; Tests prüfen den zurückgegebenen Zustand, sie greifen nicht ins DOM

### Deterministisches Warten

- Tests **DÜRFEN NICHT [MUST NOT]** feste Pausen verwenden, um sich mit der UI zu synchronisieren; jedes Warten **MUSS [MUST]** als explizite Bedingung formuliert sein (Präsenz, Sichtbarkeit, Klickbarkeit, URL-Wechsel, Ladeindikator verschwunden)
- Eine feste Pause **KANN [MAY]** nur innerhalb eines Page Objects stehen, nur für ein echt zeitbasiertes Anliegen (eine begrenzte Animation oder ein Debounce), und **MUSS [MUST]** einen begründenden Kommentar und eine kleine Obergrenze tragen
- Ein **globaler impliziter Wait** **DARF NICHT [MUST NOT]** als Synchronisationsmechanismus herangezogen werden. Er koppelt jede Element-Suche an ein verstecktes festes Timeout, verträgt sich nicht-deterministisch mit expliziten Bedingungs-Waits (beide zu vermischen ist selbst ein Anti-Pattern) und macht — am teuersten — jede *negative* Suche (ein absichtlich fehlendes Element, ein Locator-Fallback-Fehlschlag) für das volle Timeout blockierend. Setze den impliziten Wait auf null (oder eine kleine Untergrenze) und formuliere jedes Warten explizit; ein großer impliziter Wait ist die mit Abstand häufigste versteckte Ursache einer langsamen Suite

### Locator-Strategie

- Locators **MÜSSEN [MUST]** einer Robustheits-Hierarchie folgen, das Stabilste zuerst: ein dedizierter Test-Hook (z. B. `data-testid`) → Element-ID → semantischer/Rollen-Selektor → CSS → XPath als letztes Mittel
- Positionsbasiertes XPath (`//div[3]/span[2]`) **DARF NICHT [MUST NOT]** verwendet werden; Selektoren **MÜSSEN [MUST]** kosmetische Markup-Änderungen überstehen
- Ein Selektor, der allein auf einer strukturellen oder ARIA-Rolle baut (eine nackte Dialog- oder Listbox-Rolle, ein nackter Tabellen- oder Zellen-Selektor), **DARF NICHT [MUST NOT]** ungescoped verwendet werden: Komponentenbibliotheken vergeben dieselbe Rolle an unterschiedliches Chrome an unterschiedlichen Breakpoints; ein Rollen-Selektor wird daher auf seinen besitzenden Container eingegrenzt oder durch einen dedizierten Test-Hook ersetzt; der Responsive-Hazard-Katalog hinter dieser Regel ist `spec/project/e2e-test-stability/` §G

### Screenshot-Checkpoints

- Jeder Test **MUSS [MUST]** mindestens einen Screenshot aufnehmen und **MUSS [MUST]** die Standard-Checkpoints aufnehmen, wo sie zutreffen: Seitenaufbau, vor einer signifikanten Aktion, danach und jeder sichtbare Fehler-/Validierungszustand; ein Fehler-Screenshot **MUSS [MUST]** vom Harness bei jedem Test-Fehlschlag automatisch aufgenommen werden
- Screenshot-Namen **MÜSSEN [MUST]** mit der TC-ID des Tests beginnen und mit einer lesbaren Beschreibung des sichtbaren Zustands enden, damit ein Screenshot allein an seinem Dateinamen rückverfolgbar ist
- Die Screenshot-Aufnahme **MUSS [MUST]** observations-neutral sein gemäß `spec/project/e2e-test-stability/` §C: Der Capture-Helper stellt Viewport-/Fenster-Metriken wieder her und wartet auf Layout-Settling, bevor er zurückkehrt, denn ein Full-Page-Capture im Stil von `captureBeyondViewport` dehnt den Layout-Viewport und re-rendert Media-Query-abhängige UI unter dem laufenden Test

### Testprotokoll (Audit-Trail)

- Ein Lauf **MUSS [MUST]** ein maschinell erzeugtes, lesbares Protokoll (Vorgabe: Markdown) ausgeben können, das Lauf-Metadaten (mindestens Zeitstempel, Commit, Branch, Browser/Laufzeitumgebung), eine Pass-/Fail-/Skip-Zusammenfassung, Ergebnisse pro Test, die Anforderungsabdeckung und die Screenshot-Galerie mit Beschreibungen festhält
- Die Protokoll-Ausgabe **MUSS [MUST]** über ein Lauf-Flag aktiviert werden und **MUSS [MUST]** an einen zeitgestempelten, git-ignorierten Ort geschrieben werden, damit Protokolle als Historie anwachsen, ohne in die Versionskontrolle zu geraten
- Das Protokoll **MUSS [MUST]** pro Anforderung berichten, wie viele Tests ihr zugeordnet sind

### Test-Marker und Suiten

- Jeder Test **MUSS [MUST]** mindestens einen Marker tragen, der ihn klassifiziert (mindestens eine Smoke-Stufe für „lädt ohne Absturz" und eine Kernverhalten-Stufe), damit ein Projekt schnelle Teilmengen (`smoke`) unabhängig von der vollen Suite ausführen kann

### Assertions und Vorbedingungen

- Jede Assertion **MUSS [MUST]** eine beschreibende Fehlermeldung tragen, die die TC-ID und den beobachteten Wert enthält; leere oder tautologische Assertions (`assert True`, `assert page is not None`) sind verboten
- Eine fehlende Vorbedingung (nicht vorhandene Seed-Daten), die der Test nicht selbst herstellen kann, auch nicht per Self-Provisioning, wo `spec/project/e2e-test-stability/` es verlangt, **MUSS [MUST]** zu einem expliziten, begründeten Skip führen — nie zu einem stillen vorzeitigen Return, der einen Test bestehen lässt, ohne etwas zu prüfen
- Vom Test erzeugte Daten **MÜSSEN [MUST]** ein eindeutiges Suffix verwenden, um über Läufe hinweg isoliert und reproduzierbar zu bleiben; Seed-Daten mit Session-Geltungsbereich **MÜSSEN [MUST]** idempotent sein (vor dem Anlegen prüfen)
- Vorbedingungen **MÜSSEN [MUST]** über den schnellsten zuverlässigen Weg hergestellt werden — einen geseedeten API-Aufruf oder ein Fixture — **nicht** über ein Durchklicken der UI. Ein Test treibt durch den Browser nur die Interaktion, die er prüft; das Herstellen von Vorbedingungs-Zustand (Konten, Entitäten, Navigation) über die UI vervielfacht die Laufzeit und koppelt unbeteiligte Flows in jeden Test
- Ein Seeding-Fixture **DARF NICHT [MUST NOT]** Zustand herstellen, dessen Anlage das laufende System verweigern würde, entlang keiner Dimension, auf die sich ein Test stützt. Dies ist die Ausprägung von `spec/project/test-pyramid-foundation/` §„Arrangement-Treue“ für diese Stufe; jene Spec verantwortet die Regel und ihre Ausnahme, und dieser Punkt **DARF NICHT [MUST NOT]** eines von beiden wiederholen. Spezifisch ist hier die **Form, die das Risiko auf dieser Stufe annimmt**: Eine E2E-Suite doubelt typischerweise überhaupt keinen Kollaborateur, ihr Arrangement ist also das Fixture — und ein Fixture, das direkt in den Speicher schreibt, überspringt, was der Anlage-Pfad der Anwendung durchsetzt: einen vom Aufrufer gelieferten Bezeichner, den jener Pfad verwirft, eine Eindeutigkeitsregel, die nur die Anwendung prüft. Die Browser-Assertions oben bleiben spezifisch und falsifizierbar und bestätigen dabei einen Zustand, den das System nicht erreichen kann; der Lauf, der schließlich scheitert, tut es im Setup eines anderen Tests statt in dem, der geseedet hat

### Spec-Rückverfolgbarkeit

- Jeder Test **MUSS [MUST]** in seinem Docstring/seinen Metadaten die TC-ID benennen, die er umsetzt, sowie den Anforderungs-/Spec-Fall, auf den er verweist; die TC-IDs der Suite und die der Anforderung **KÖNNEN [MAY]** sich in der Nummerierung unterscheiden — dann **MUSS [MUST]** eine explizite Zuordnung die Verbindung herstellen
- Die Rückverfolgbarkeit **MUSS [MUST]** in den Test-Artefakten selbst getragen werden (Docstrings, Namen, Protokoll-Abdeckungstabelle); ein separater maschinenlesbarer Rückverfolgbarkeits-Index **DARF NICHT [MUST NOT]** ausgegeben werden, bevor ein nachgelagerter Leser das benötigte Schema festlegt

### Selenium-+-pytest-Referenzprofil (Standardvorschlag)

Dieses Profil ist der Standardvorschlag für ein Projekt, das keinen Stack angibt, und die konsumierenden Agents nehmen es in diesem Fall an. Es ist eine Referenz, keine Pflicht: Die Regeln dieses Abschnitts gelten nur für eine Suite, die das Profil nutzt. Ein Projekt auf einem anderen Stack, auch ein Python-Projekt, das eine andere Wahl festhält (zum Beispiel Playwright), ersetzt diesen Abschnitt vollständig, erfüllt aber weiter den Kern oben.

- Die Suite **MUSS [MUST]** unter `tests/e2e/` liegen, mit: `conftest.py` (Session-Fixtures, CLI-Optionen, idempotente Seed-Daten, Marker-Registrierung), `protocol_plugin.py` (dem Protokoll-Generator), `requirements.txt`, einem `pages/`-Paket mit `base_page.py` plus einem `<entity>_<view>_page.py` pro Seite und `test_<req>_<thema>.py`-Testmodulen, gruppiert nach Anforderung
- Das Browser-Fixture **MUSS [MUST]** Session-Geltungsbereich haben, standardmäßig auf Headless-Chrome laufen, Firefox über eine `--browser`-Option unterstützen und die Optionen `--base-url` und `--generate-protocol` bereitstellen; die Base-URL **MUSS [MUST]** eine konfigurierbare Option sein, nie ein fest verdrahteter Host. Ein Projekt, das auf ein **Browser-Fixture pro Test (Function-Scope)** ausweichen muss, um Zustands-Verschleppung zwischen Tests zu vermeiden, **MUSS [MUST]** den Grund dokumentieren und die zusätzliche Session-Allokation pro Test als bekannte Kosten behandeln, die anderswo auszugleichen sind — durch weniger, ausschließlich journey-basierte E2E-Tests und API-geseedete Vorbedingungen statt UI-Durchklicken
- `BasePage` **MUSS [MUST]** die Warte-/Interaktions-Helfer bereitstellen (`navigate`, `wait_for_element`, `wait_for_element_visible`, `wait_for_element_clickable`, `wait_for_loading_complete`, `wait_for_url_contains`, framework-kompatibles Leeren/Füllen von Feldern); die Marker `smoke`, `core_crud`, `requires_auth` **MÜSSEN [MUST]** registriert sein
- Die neben dieser Spec mitgelieferten Referenz-Templates (`templates/`) sind der kanonische Ausgangspunkt nach Gen-Standard; `e2e-test-generator` **MUSS [MUST]** sie als anzupassendes Grundgerüst behandeln, und `e2e-test-reviewer` **MUSS [MUST]** sie als Konformitäts-Basislinie behandeln

### Konsumierende Agents und Skill

- `e2e-test-generator` **MUSS [MUST]** diese Spec zitieren, gegen den angegebenen Stack aufsetzen (mit dem Referenzprofil als Vorgabe), data-testid-priorisierte Locators, Screenshot-Checkpoints, Marker und Protokoll-Integration verdrahten und rohe Locator-Aufrufe ausschließlich in Page Objects halten
- `e2e-test-reviewer` **MUSS [MUST]** eine bestehende Suite gegen den Kern dieser Spec (und das Referenzprofil, wenn das der Stack ist) prüfen, ein checklistenbasiertes Konformitäts-Urteil berichten und nur minimale, gezielte Korrekturen anwenden statt neu zu generieren
- `e2e-result-reviewer` **MUSS [MUST]** Protokoll und Screenshots eines Laufs lesen und sie visuell gegen die Anforderungs-/TC-Specs prüfen und priorisierte Befunde mit Bezug zu Anforderungs-/TC-IDs zurückgeben; er **DARF NICHT [MUST NOT]** Code oder Tests bearbeiten (read-only)
- `test-pyramid-check` **MUSS [MUST]** die Stufen-Vollständigkeit gegen `spec/project/test-pyramid-foundation/` und die E2E-Disziplin gegen diese Spec auditieren und einen Lückenbericht zurückgeben; er **DARF NICHT [MUST NOT]** Tests erzeugen oder verändern
- Jeder der drei Agents und der Skill **MUSS [MUST]** diese Spec zitieren, und seine `description` **MUSS [MUST]** ihn von den anderen sowie von `test-case-derivation` und `quality-gate` abgrenzen
- Die Grenze zwischen dieser Spec und `spec/project/test-case-derivation/` **MUSS [MUST]** in beiden Specs entlang der Verantwortung gezogen sein, nicht danach, ob eine Fähigkeit geteilt oder projektlokal ist

## Akzeptanzkriterien

- [ ] Jede bindende Anforderung außerhalb des Referenzprofil-Abschnitts, abgesehen von dessen Nennung als Vorgabe, ist in Fähigkeiten formuliert, die jeder Browser-Automatisierungs-Stack bietet, ohne eine konkrete Bibliothek, Sprache oder ein Runner-Werkzeug zu benennen
- [ ] Ein Konsumenten-Projekt benennt den Stack, der den Kern umsetzt; ein Projekt ohne diese Angabe wird gegen das Selenium-+-pytest-Referenzprofil aufgesetzt und geprüft
- [ ] Ein Python-Projekt auf einem anderen Stack als dem Referenzprofil hat diese Wahl festgehalten und wird allein gegen den Kern geprüft; kein Befund verlangt von ihm das Referenzprofil
- [ ] Diese Spec nennt `spec/project/test-pyramid-foundation/` als Eigentümerin des Stufenmodells, der funktionalen Stufen-Taxonomie, des Gebots der Stufen-Vollständigkeit und der Arrangement-Treue-Regel samt ihrer Ausnahme, definiert nichts davon selbst oder abweichend und setzt kein numerisches Coverage-Ziel
- [ ] Die Suite jedes Features ist gemäß `spec/project/test-pyramid-foundation/` stufen-vollständig, und jedes Verhalten ist auf der niedrigsten Stufe getestet, die Vertrauen gibt: Ihre E2E-Tests verifizieren User-Journeys, und keiner prüft Logik oder ein Einzelflächen-Detail auf Feldebene (Sichtbarkeit, Aktivierungszustand, Label, Validierungsmeldung, Berechnungsergebnis), das eine tiefere Stufe mit Vertrauen verifizieren kann
- [ ] Das System unter Test läuft mit echter eigener Benutzeroberfläche, echten Services und echten Datenspeichern, und kein Test doubelt eines davon; jedes Double vertritt ein externes System, das das Projekt nicht kontrolliert, und ist mit seiner Kategorie aus `spec/project/test-pyramid-foundation/` benannt
- [ ] Tests prüfen den Zustand, den ein Nutzer nach der Journey beobachten kann; eine Assertion auf die erfolgten Aufrufe steht nur dort, wo die Interaktion mit einem gedoubelten externen System selbst der Vertrag ist, und ein Review markiert Over-Mocking
- [ ] Eine Suite, die über die Größenordnung des Geschwindigkeitsbudgets hinauswächst, wurde auf Tests geprüft, die auf eine tiefere Stufe gehören; wiederholte Läufe gegen denselben Build liefern dasselbe Ergebnis, unabhängig von Ausführungsreihenfolge oder parallelen Läufen
- [ ] Die Suite läuft nach Zeitplan oder in einer eigenen Stufe und blockiert nicht jeden Pull Request, es sei denn, das Risikoprofil des Projekts rechtfertigt es, Pull Requests davon abhängig zu machen, oder ein anderer Grund für die Abweichung ist festgehalten
- [ ] Kein Test ruft die Element-Suchprimitive des Treibers auf: Jede UI-Interaktion läuft über ein Page Object, das von der gemeinsamen Basis mit ihren Navigations-, Warte- und Interaktions-Helfern abgeleitet ist und Seitenzustand und Interaktionen als benannte Methoden anbietet, und Tests prüfen den Zustand, den diese Methoden zurückgeben
- [ ] Jedes Warten ist eine explizite Bedingung, und der implizite Wait steht auf null oder einer kleinen Untergrenze, auf die sich kein Test verlässt; eine feste Pause steht nur innerhalb eines Page Objects, für ein echt zeitbasiertes Anliegen, mit begründendem Kommentar und kleiner Obergrenze
- [ ] Jeder Locator nutzt die stabilste Option der Locator-Hierarchie, die sein Element bietet, und übersteht eine kosmetische Markup-Änderung; keiner ist ein positionsbasiertes XPath, und keiner, der allein auf einer strukturellen oder ARIA-Rolle baut, wird ohne Eingrenzung auf seinen besitzenden Container verwendet
- [ ] Jeder Test hinterlässt mindestens einen Screenshot und je einen für jeden zutreffenden Standard-Checkpoint (Seitenaufbau, vor und nach einer signifikanten Aktion, sichtbarer Fehler-/Validierungszustand), und das Harness ergänzt bei jedem fehlschlagenden Test einen Fehler-Screenshot; jeder Screenshot-Name beginnt mit der TC-ID und endet mit einer lesbaren Beschreibung des sichtbaren Zustands
- [ ] Nach der Rückkehr einer Screenshot-Aufnahme sind die Viewport- und Fenster-Metriken dieselben wie davor, und das Layout hat sich gesetzt, gemäß `spec/project/e2e-test-stability/` §C
- [ ] Ein Lauf mit dem Protokoll-Flag schreibt ein maschinell erzeugtes, lesbares Protokoll (Vorgabe: Markdown) an einen zeitgestempelten, git-ignorierten Ort, und ein Lauf ohne das Flag schreibt keines; das Protokoll enthält die Lauf-Metadaten (mindestens Zeitstempel, Commit, Branch, Browser/Laufzeitumgebung), eine Pass-/Fail-/Skip-Zusammenfassung, Ergebnisse pro Test, die Zahl der jeder Anforderung zugeordneten Tests und die Screenshot-Galerie mit Beschreibungen
- [ ] Jeder Test trägt mindestens einen klassifizierenden Marker, die Marker umfassen mindestens eine Smoke-Stufe und eine Kernverhalten-Stufe, und die Smoke-Teilmenge läuft ohne den Rest der Suite
- [ ] Die Fehlermeldung jeder Assertion zeigt die TC-ID und den beobachteten Wert, und keine Assertion ist leer oder tautologisch
- [ ] Ein Test, der eine benötigte Vorbedingung nicht herstellen kann, auch nicht per Self-Provisioning, wo `spec/project/e2e-test-stability/` es verlangt, endet als Skip mit genanntem Grund, nie als bestanden
- [ ] Zwei aufeinanderfolgende Läufe gegen dasselbe System brauchen kein Aufräumen dazwischen: Vom Test erzeugte Daten tragen ein eindeutiges Suffix und kollidieren nie, und Seed-Daten mit Session-Geltungsbereich existieren nur einmal
- [ ] Jede Vorbedingung kommt über den schnellsten zuverlässigen Weg, einen geseedeten API-Aufruf oder ein Fixture, und kein Test klickt sich durch die UI zu einem Zustand, den er nicht prüft; kein Seeding-Fixture stellt Zustand her, dessen Anlage das laufende System in einer Dimension verweigern würde, auf die sich ein Test stützt, sofern nicht die in `spec/project/test-pyramid-foundation/` definierte Ausnahme greift
- [ ] Jeder Test benennt die umgesetzte TC-ID und den Anforderungsfall, auf den er verweist, und abweichende Nummerierung wird durch eine explizite Zuordnung überbrückt; diese Rückverfolgbarkeit steht in Docstrings, Namen und Protokoll-Abdeckungstabelle, und die Suite gibt keinen separaten maschinenlesbaren Index aus, bevor ein nachgelagerter Leser das benötigte Schema festgelegt hat
- [ ] Das Selenium-+-pytest-Referenzprofil ist vollständig genug, dass ein Python-Projekt allein aus den mitgelieferten Templates eine konforme Suite aufsetzen kann
- [ ] Eine Referenzprofil-Suite liegt unter `tests/e2e/` und enthält `conftest.py`, `protocol_plugin.py`, `requirements.txt`, `pages/base_page.py`, ein `<entity>_<view>_page.py` pro Seite und nach Anforderung gruppierte `test_<req>_<thema>.py`-Module, jeweils mit dem Inhalt, den das Profil ihnen zuweist
- [ ] Ein Referenzprofil-Lauf ohne Optionen startet einen Headless-Chrome für die ganze Session, `--browser` stellt ihn auf Firefox um, `--base-url` und `--generate-protocol` werden angenommen, und kein Host ist fest verdrahtet; ein Projekt mit einem Browser im Function-Scope nutzt ihn stattdessen, um Zustands-Verschleppung zwischen Tests zu vermeiden, hat diesen Grund dokumentiert und gleicht die zusätzlichen Session-Kosten durch weniger, ausschließlich journey-basierte E2E-Tests und API-geseedete Vorbedingungen aus
- [ ] In einer Referenzprofil-Suite stellt `BasePage` jeden Warte- und Interaktions-Helfer bereit, den das Profil nennt, und die Marker `smoke`, `core_crud` und `requires_auth` sind registriert
- [ ] `test-pyramid-check` gibt einen Lückenbericht zurück, der pro Feature E2E-Disziplin-Verstöße gegen diese Spec sowie vorhandene oder fehlende Stufen gegen `spec/project/test-pyramid-foundation/` markiert, und sein Lauf erzeugt oder verändert keinen Test
- [ ] `e2e-test-generator` setzt gegen den angegebenen Stack auf, als Vorgabe gegen das Referenzprofil durch Anpassen der mitgelieferten `templates/`; in seinem Ergebnis sind data-testid-priorisierte Locators, Screenshot-Checkpoints, Marker und Protokoll-Integration verdrahtet, und rohe Locator-Aufrufe stehen nur in Page Objects
- [ ] `e2e-test-reviewer` gibt ein checklistenbasiertes Urteil gegen den Kern dieser Spec zurück und bei einer Referenzprofil-Suite auch gegen das Profil mit den mitgelieferten `templates/` als Basislinie; seine Änderungen sind minimale, gezielte Korrekturen, nie eine neu generierte Suite
- [ ] `e2e-result-reviewer` liest das Protokoll eines Laufs, prüft dessen Screenshots visuell gegen die Anforderungs-/TC-Specs und gibt priorisierte Befunde mit Bezug zu Anforderungs-/TC-IDs zurück, ohne Code oder Tests zu bearbeiten
- [ ] Jeder der drei Agents und der Skill zitiert diese Spec, und jede `description` grenzt ihn von den anderen sowie von `test-case-derivation` und `quality-gate` ab
- [ ] `test-case-derivation/{en,de}.md` und diese Spec widersprechen sich nicht: Beide ziehen die Grenze zueinander entlang der Verantwortung, nicht entlang „geteilt vs. projektlokal"

## Referenzen

- [R1] Agent-Autorenregeln, denen die drei Agents folgen: `spec/claude/agent-management/`
- [R2] Skill-Autorenregeln und die Skill-vs-Agent-Entscheidung: `spec/claude/skill-management/`, `spec/claude/skill-vs-agent/`
- [R3] Abstrakte Testfall-Ableitung, abgegrenzt gegen diese Spec: `spec/project/test-case-derivation/`
- [R4] Ausführungs-Gate der schnellen Stufen, abgegrenzt gegen diese Spec: `spec/project/quality-gate/`
- [R5] Page Object Model (Hintergrund-Methodik): <https://martinfowler.com/bliki/PageObject.html>
- [R6] Test-Pyramide-Fundament (Stufenmodell und Taxonomie, auf denen die E2E-Stufe dieser Spec aufsitzt; Eigentümer von Stufen-Vollständigkeit und Coverage-Governance): `spec/project/test-pyramid-foundation/`
- [R7] `spec/project/behavior-driven-development/`: besitzt die BDD-Szenario-/Spezifikationsebene über diesen Ausführungsmechaniken; ihre Szenario-Steps delegieren an die Page Objects dieser Spec
- [R8] `spec/project/bdd-page-object-integration/`: besitzt den BDD-zu-Page-Object-Integrations- und Entkopplungs-Vertrag; die Page Objects dieser Spec werden dort konsumiert, ohne von der BDD-Ebene abzuhängen
- [R9] `spec/project/e2e-test-stability/`: das Laufzeit-Stabilitäts-Komplement zu diesem Suite-Form-Standard; dessen §G besitzt den Responsive-/Viewport-Hazard-Katalog, gegen den die Ungescoped-Rollen-Locator-Regel schützt
- [R10] `spec/project/test-falsifiability/`: die tier-übergreifende Falsifizierbarkeits-Taxonomie; sie generalisiert das Tautologie-Assertion-Verbot und die Silent-Early-Return-Regel dieser Spec als ihre T2-Kategorie

## Offene Fragen

- Ob ein zweites, gleichermaßen ausgearbeitetes Playwright-Referenzprofil mitgeliefert werden sollte, sobald ein Portfolio-Projekt es braucht, oder ob das Selenium-Profil plus der framework-neutrale Kern als Leitfaden für einen anderen Stack genügt. Vorläufige Vorgabe, bis ein Konsument die Frage erzwingt: nur das Selenium-Profil mitliefern und für andere Stacks auf den Kern bauen.
