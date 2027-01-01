# Cookiecutter-Template-Autorenschaft

Status: draft

## Kontext
<!-- Warum existiert diese Spec? Welches Problem, welches Nutzer-Bedürfnis oder welche Einschränkung treibt sie? -->

Das Portfolio verwendet [Cookiecutter](https://www.cookiecutter.io/) als kanonisches Scaffolding-Werkzeug für neue Projekte, die schon mit dem ersten Commit in spec-konformer Form starten sollen. Der `cookiecutter-template-author`-Agent verfasst diese Templates heute bereits, aber er tut das gegen ein Set von MUSTs, das nur im Body des Agents lebt — es gibt keine Spec, gegen die ein Reviewer den Agent auditieren kann, keine Spec, die ein Folge-Agent lesen kann, und keine Spec, gegen die der `spec-drift-audit`-Prozess Implementierungen vergleichen kann. Diese Spec hebt diese MUSTs in dieselbe Form, die jede andere Portfolio-Capability nutzt: eine normative Anforderungsliste, testbare Akzeptanzkriterien und eine klare Grenze zu Nachbar-Specs (`project-structure`, `pull-request-workflow`, `branching-model`, `release-automation`, `release-skill-layer`).

Ein Cookiecutter-Template in diesem Portfolio ist ein Projekt-Scaffold-Artefakt, das in einem Schritt ein neues Repository rendert, dessen Initial-Commit jeden anwendbaren MUSS in diesen Nachbar-Specs erfüllt. Das Template trägt eigene Hooks (`pre_prompt.py`, `pre_gen_project.py`, `post_gen_project.py`), eine eigene `cookiecutter.json`-Variablenform und ein eigenes Test-Harness (`pytest-cookies` plus eine GitHub-Actions-Matrix). Diese Spec regelt dieses Artefakt: was das Template ausliefern MUSS, welche Hooks es laufen lässt, wie seine Tests den gerenderten Output prüfen und welche Anti-Patterns es ablehnen MUSS.

Leser: Autoren des `cookiecutter-template-author`-Agents und der von ihm erzeugten Templates, Reviewer, die ein Template gegen die benachbarten Scaffolding-Specs prüfen, sowie der `spec-drift-audit`-Prozess, der Template-Implementierungen gegen diese Spec abgleicht.

## Ziele
<!-- Was diese Spec erreichen will. Stichpunkte, outcome-orientiert. -->
- Jedes im Portfolio verfasste Cookiecutter-Template rendert ein Projekt, dessen Initial-Commit jeden anwendbaren MUSS in `spec/project/project-structure/`, `spec/project/pull-request-workflow/`, `spec/project/branching-model/`, `spec/project/release-automation/` und `spec/project/release-skill-layer/` erfüllt
- Templates liefern ein `pytest-cookies`-basiertes Test-Harness aus, das den gerenderten Output prüft, sodass eine Regression in einer Nachbar-Spec die CI des Templates bricht, bevor es ausgeliefert wird
- Die Cookiecutter-Hooks (`pre_prompt.py`, `pre_gen_project.py`, `post_gen_project.py`) folgen einem dokumentierten Kontrakt — was jeder darf und nicht darf, welche Nebeneffekte erlaubt sind, wie sie mit dem gerenderten Tree interagieren
- Der `cookiecutter-template-author`-Agent hat einen normativen Anker, gegen den ihn `spec-readiness-reviewer` auditieren und den der periodische `spec-drift-audit`-Prozess abgleichen kann
- Neue Portfolio-Templates erben dieselbe Anti-Pattern-Liste (keine committeten virtualenv-Verzeichnisse, kein gerendertes `__pycache__`, keine hartcodierten Secrets, keine ungetesteten Hook-Seiteneffekte, …) statt dass jedes Template sie neu entdeckt

## Nicht-Ziele
<!-- Explizit außerhalb des Scopes. Verhindert Scope-Creep. -->
- Das Konsumieren eines existierenden Templates (ein gewöhnlicher `cookiecutter <url>`-Aufruf braucht keine Spec und keinen Agent)
- Generisches Python-Projekt-Bootstrap ohne Cookiecutter-Bezug (verwende die Standard-Python-Projektstruktur aus `spec/project/project-structure/`)
- Copier- oder cruft-Templates — die haben andere Anti-Patterns und andere Hook-Kontrakte; Querverweise auf sie gehören in den Agent-Body, nicht in diese Spec. Eine eigene `copier-template-authoring`- / `cruft-template-authoring`-Spec wird nur dann erstellt, wenn das Portfolio tatsächlich ein solches Template ausliefert.
- Templates, die absichtlich von den nolte-Portfolio-Specs abweichen (out-of-scope für den Agent und für diese Spec; die Abweichung verlangt einen expliziten Waiver außerhalb dieser Oberfläche)
- Das Render-Zeit-`cookiecutter.json`-Variablen-Schema (variiert pro Template by Design — die Spec regelt die Form des resultierenden Projekts, nicht die Eingabeform)
- Visuelle Identität oder Branding des gerenderten Projekts (Per-Template-Entscheidung, gegated durch die `mkdocs-material`-Palette-Einstellungen des gerenderten Projekts)

## Anforderungen
<!-- RFC-2119-Schlüsselwörter verwenden: MUSS, SOLLTE, KANN. Eine atomare Anforderung pro Stichpunkt. -->

### Rendered-Project-Konformität

- **MUSS [MUST]** ein Projekt rendern, dessen Initial-Commit jeden MUSS in `spec/project/project-structure/` erfüllt: die sieben Basis-Dateien / Ordner (`README.md`, `LICENSE`, `.gitignore`, `Taskfile.yml`, `mkdocs.yml` wenn Docs ausgeliefert werden, `.github/`, `pyproject.toml` oder Äquivalent), die Basis-GitHub-Configs (`.github/settings.yml`, `release-drafter.yml`, `boring-cyborg.yml`, jeweils mit ihrem Probot-`extends:`-Pointer) und das vom project-structure-mandierte Renovate-Setup
- **MUSS [MUST]** ein Projekt rendern, dessen Initial-Commit die in `spec/project/branching-model/` definierte Branching-Form erfüllt: mindestens einen `develop`-Branch (`main` legt der User mit dem ersten Release an), keinen committeten Feature-Branch-State, keine committete Working-Tree-Verschmutzung (`__pycache__`, `.venv`, `node_modules`, Build-Artefakte)
- **MUSS [MUST]** ein `.github/workflows/`-Set rendern, das `spec/project/release-automation/` und `spec/project/release-skill-layer/` für den gewählten Release-Flow erfüllt: einen `release-drafter`-Workflow beim PR-Merge auf `develop`, einen `release-publish.yml`-Workflow, den das `release-publish-trigger`-Skill dispatchen kann, und den Required-Checks-Kontrakt auf `develop` gemäß `spec/project/workflow-health/`
- **MUSS [MUST]** ein `.github/PULL_REQUEST_TEMPLATE.md` und ein Issue-Template-Set rendern, das `spec/project/pull-request-workflow/` und `spec/project/github-issue-templates/` erfüllt (sofern das gerenderte Projekt überhaupt Issues / PRs ausliefern soll)
- **MUSS [MUST]** ein Taskfile rendern, dessen Targets der Portfolio-Konvention entsprechen: `task install`, `task lint`, `task test`, `task docs` (wenn Docs ausgeliefert werden), `task release` (wenn Release-Flow verdrahtet ist); jedes Target ruft die projekt-lokale Toolchain auf statt sich auf global installierte Binaries zu verlassen, und das Taskfile ist aus den `templates/` abgeleitet, die `spec/project/taskfile/` ausliefert. Das kanonische Target-Vokabular, das Namespacing-Schema und die Regeln zur Argument-Durchreichung bleiben im Besitz von `spec/project/taskfile/` und werden von dieser Anforderung nicht wiederholt
- **SOLLTE [SHOULD]** ein Taskfile rendern, das portfolio-übliche Automation (MkDocs, pre-commit und ähnliche Cross-Repo-Belange) über einen `includes:`-Block aus der geteilten [`nolte/taskfiles`](https://github.com/nolte/taskfiles)-Sammlung konsumiert, wo diese Sammlung den Bedarf mit einem lauffähigen Target abdeckt, statt äquivalente Targets inline nachzubauen — gemäß `spec/project/taskfile/` §Geteilte Taskfiles. Ein Template, das tatsächlich geteiltes Verhalten lokal nachbaut, gibt jedem gerenderten Projekt eine private Kopie mit, die Upstream-Fixes nie erreichen; umgekehrt liefert ein Template, das an ein nicht existierendes eingebundenes Target delegiert oder an eines, dessen Umgebungsannahmen im gerenderten Projekt nicht zutreffen, ein Taskfile aus, das beim ersten Aufruf fehlschlägt. Prüfe den Include, bevor du an ihn delegierst
- **MUSS [MUST]**, wenn das gerenderte Taskfile tatsächlich Dateien aus `nolte/taskfiles` einbindet, die Quell-Location über eine einzige Variable (zum Beispiel `TASK_COLLECTION_BASE`) mit explizitem Ref pinnen und einen CI-Workflow rendern, der sowohl `TASK_X_REMOTE_TASKFILES=1` setzt als auch jedes Target nicht-interaktiv aufruft (`task --yes <target>`), überall dort, wo diese Includes auflösen. Tasks Remote-Taskfile-Auflösung ist experimentell, standardmäßig aus und zusätzlich hinter einem Trust-Prompt, den ein CI-Runner mangels Terminal nicht beantworten kann — fehlt eines der beiden Teile, schlägt das gerenderte Projekt bereits im ersten CI-Lauf fehl
- **MUSS [MUST]** im gerenderten Projekt einen `AUDIENCES.md`-Stub oder einen `## Audiences`-README-Abschnitt gemäß `spec/project/audience-identification/` einschließen, sodass das gerenderte Projekt mit dem Audience-Identifikations-Schritt startet statt ihn nachzurüsten
- **DARF NICHT [MUST NOT]** committete Secrets, hartcodierte API-Keys oder Credentials irgendwelcher Form rendern — auch nicht in Beispiel- oder Test-Dateien. Render-Zeit-Secrets gelangen über `.env.example` oder eine äquivalente Platzhalter-Form ins Projekt.

### Hook-Kontrakt

- **MUSS [MUST]** `pre_prompt.py` auf read-only Operationen und Variablen-Validierungs-Logik beschränken. Der Hook **DARF NICHT [MUST NOT]** das Dateisystem außerhalb seines eigenen ephemeren Arbeitsverzeichnisses mutieren, **DARF NICHT [MUST NOT]** Netzwerkaufrufe machen und **DARF NICHT [MUST NOT]** Shell-Prozesse spawnen, die Seiteneffekte produzieren.
- **MUSS [MUST]** `pre_gen_project.py` auf Validierung, Normalisierung und Abbruch-Logik beschränken (eine klare Fehlermeldung drucken und `sys.exit(1)` für ungültige Eingaben). Der Hook **DARF NICHT [MUST NOT]** den gerenderten Projekt-Tree vor dem Rendern mutieren — er läuft per Design *vor* der Generierung und der Tree existiert noch nicht.
- **MUSS [MUST]** `post_gen_project.py` auf Operationen beschränken, die das gerenderte Projekt finalisieren: Dateien / Ordner entfernen, gegen die der User per `cookiecutter.json`-Variablen optiert hat, ein git-Repository initialisieren (`git init` ist erlaubt; `git remote add` und `git push` sind verboten), `pre-commit install` laufen lassen und ein finales „Nächste Schritte"-Banner drucken. Der Hook **DARF NICHT [MUST NOT]** Abhängigkeiten installieren (Python, Node, System), **DARF NICHT [MUST NOT]** Netzwerkaufrufe machen und **DARF NICHT [MUST NOT]** Dateien außerhalb des gerenderten Projekt-Trees modifizieren.
- **MUSS [MUST]** jeden Hook-Seiteneffekt durch einen `pytest-cookies`-Test verifizierbar machen (siehe §Test-Harness unten); ein Hook, der den gerenderten Tree ohne abdeckenden Test mutiert, ist ein Autoren-Fehler
- **SOLLTE [SHOULD]** jeden Hook unter ~100 Zeilen Python halten; längere Hooks deuten darauf hin, dass die Verantwortung zu einem separaten Skill oder einem Runtime-Tool gehört, nicht zum Template
- **KANN [MAY]** das gerenderte Projekt zum `audience-identify`-Skill als Post-Generation-Nächster-Schritt verweisen (im Banner gedruckt, nicht automatisch aufgerufen), sodass der Operator dem spec-mandierten Audience-Identifikations-Flow direkt nach der Generierung folgt. Dies bleibt by Design KANN (banner-only): Der Hook des gerenderten Projekts ist kein Skill und **DARF NICHT [MUST NOT]** das Skill-Tool aufrufen (siehe `spec/claude/skill-vs-agent/`, die einem Agent verbietet, das Skill-Tool im Namen des Users aufzurufen), und das `cookiecutter-template-manage`-Skill zur Authoring-Zeit kann den Generierungs-Zeit-Kontext des Konsumenten nicht erreichen. Ein Upgrade auf automatisches Dispatch verlangt einen neuen Generierungs-Zeit-Wrapper, keine Änderung am Hook-Kontrakt.

### Test-Harness

- **MUSS [MUST]** eine `pytest-cookies`-Test-Suite ausliefern, die das Template mit einem repräsentativen Variablen-Set rendert und prüft, dass der gerenderte Tree jeden MUSS in §Rendered-Project-Konformität erfüllt
- **MUSS [MUST]** die Test-Suite in eine GitHub-Actions-Matrix verdrahten, die das Template auf mindestens den in `pyproject.toml` (oder Äquivalent) deklarierten Python-Versionen und mindestens dem OS prüft, das dem Ziel des gerenderten Projekts entspricht — typischerweise `ubuntu-latest`. Wenn das gerenderte Ziel eines Templates Windows-Ausführung impliziert (Windows-Binär-Releases, eine Home-Assistant-Integration), löst sich „das OS, das dem Ziel des gerenderten Projekts entspricht" zu der Aufnahme von `windows-latest` in die Matrix dieses Templates auf.
- **MUSS [MUST]** Post-Generation-Hook-Outcomes mechanisch prüfen (Datei vorhanden, Datei nicht vorhanden, `pre-commit`-Install-Zustand, …) statt über Banner-Output-Inspektion
- **SOLLTE [SHOULD]** einen „Zweimal rendern mit identischen Variablen ergibt identische Trees"-Idempotenz-Test einschließen, sodass nicht-deterministische Hooks zur Template-CI-Zeit erkannt werden
- **KANN [MAY]** eine „Rendern mit optionalen Features aus, dann an"-Matrix-Dimension einschließen, wenn die `cookiecutter.json` des Templates Feature-Toggle-Variablen exponiert; das erkennt Features, die heimlich voneinander abhängen

### Anti-Pattern-Refusal

Das Template **DARF NICHT [MUST NOT]** eines der folgenden rendern:

- Committete `.venv/`, `node_modules/`, `__pycache__/`, `.pytest_cache/`, Build-Artefakte oder anderen ignorierbaren Working-Tree-State
- Editor-spezifische Konfiguration außerhalb der Portfolio-Konvention (`.idea/`, `.vscode/settings.json` mit User-spezifischen Pfaden)
- Hartcodierte User-spezifische Pfade (`/home/<user>/`, `C:\\Users\\<user>\\`) in irgendeiner gerenderten Datei
- Dokumentation, die der tatsächlichen Form des gerenderten Projekts widerspricht (ein `README.md`, das Dateien dokumentiert, die das Template nicht rendert)
- `LICENSE`-Dateien, die wortwörtlich aus einem anderen Projekt kopiert wurden, ohne dass SPDX-Bezeichner und Copyright-Holder-Felder für das gerenderte Projekt korrekt gefüllt sind
- Ein `CHANGELOG.md` mit Platzhalter-Einträgen, das vortäuscht, das gerenderte Projekt habe Releases ausgeliefert, obwohl es das nicht hat

### Dokumentation

- **MUSS [MUST]** ein Template-Level-`README.md` ausliefern (am Repository-Root des Templates, separat vom `README.md` des gerenderten Projekts), das benennt: was das Template rendert, die `cookiecutter.json`-Variablenform, die optionalen Features und ihre Toggles, den Post-Generation-Banner-Output und den Link zu dieser Spec
- **MUSS [MUST]** den Agent, der dieses Template verfasst (`cookiecutter-template-author`), als kanonisches Authoring-Tool im Template-Level-README deklarieren
- **SOLLTE [SHOULD]** eine `docs/` MkDocs-Site für das Template selbst ausliefern, wenn das Template mehr als ~20 Variablen rendert, sodass die Variablenoberfläche auffindbar bleibt

### Spec-Quelle

Diese Anforderungen binden den `cookiecutter-template-author`-Agent, der diese Spec und das gebundene Spec-Korpus (`project-structure`, `pull-request-workflow`, `branching-model`, `release-automation`, `release-skill-layer`, `audience-identification`, `workflow-health`, `github-issue-templates`) zur Laufzeit liest.

- **MUSS [MUST]** diese Spec und das gesamte gebundene Korpus aus dem aufrufenden Repository lesen, sobald dieses `spec/project/cookiecutter-template-authoring/` enthält; das Repository des Aufrufers ist die maßgebliche Quelle, und seine Kopie gilt überall dort, wo sie von einer anderen abweicht
- **MUSS [MUST]** diese Spec und das gesamte gebundene Korpus nur dann aus dem Spec-Baum des installierten `nolte-shared`-Plugins lesen, wenn das aufrufende Repository überhaupt kein `spec/project/cookiecutter-template-authoring/` enthält, und zwar als versionierte Portfolio-Basis
- **DARF NICHT [MUST NOT]** beide Quellen in einem Lauf mischen, auch nicht in einem aus einem Checkpoint fortgesetzten Lauf, der die zu Beginn gewählte Quelle beibehält: Enthält der Aufrufer diese Spec, aber fehlt ihm ein Thema des gebundenen Korpus, hält der Agent an und meldet das fehlende Thema, statt die Lücke aus der Plugin-Kopie zu füllen
- **MUSS [MUST]** in jedem Bericht die verwendete Quelle nennen, `caller repository` oder `nolte-shared plugin copy`, und bei der Plugin-Kopie die Plugin-Version aus der `.claude-plugin/plugin.json` des Plugins (`unknown`, wenn sie nicht lesbar ist), sodass sich ein gerendertes Template auf die Spec-Version zurückführen lässt, gegen die es geprüft wurde
- **MUSS [MUST]**, wenn er die Plugin-Kopie liest, obwohl das aufrufende Repository eigene Themen des gebundenen Korpus enthält (zum Beispiel `spec/project/project-structure/`), diese Themen des Aufrufers im Bericht als nicht verwendet auflisten, sodass der Operator sieht, dass sie den Lauf nicht bestimmt haben
- **DARF NICHT [MUST NOT]** aus Trainingswissen oder aus einem Spec-Stand außerhalb dieser beiden Quellen arbeiten; enthält keine der beiden Quellen eine benötigte Spec, hält der Agent an und meldet sie

## Akzeptanzkriterien
<!-- Testbare, prüfbare Bedingungen. Ein Reviewer kann jedes als erledigt/nicht erledigt markieren. -->
- [ ] Jedes Cookiecutter-Template im Portfolio rendert ein Projekt, dessen Initial-Commit jeden anwendbaren MUSS in `project-structure`, `branching-model`, `release-automation` und `release-skill-layer` erfüllt, den Required-Checks-Kontrakt auf `develop` gemäß `workflow-health` einhält und, sofern das Projekt Issues oder PRs ausliefert, `pull-request-workflow` und `github-issue-templates` erfüllt; verifizierbar dadurch, dass die `pytest-cookies`-Test-Suite des Templates grün läuft, die ein repräsentatives Variablen-Set rendert und jede verpflichtende Anforderung aus §Rendered-Project-Konformität prüft
- [ ] Jedes Template liefert eine `pytest-cookies`-Test-Suite aus, die in eine GitHub-Actions-Matrix verdrahtet ist, die jede in `pyproject.toml` (oder Äquivalent) deklarierte Python-Version und das Ziel-OS des gerenderten Projekts abdeckt, einschließlich `windows-latest`, wo dieses Ziel Windows-Ausführung impliziert; die CI im Template-Repo beweist, dass die Suite läuft
- [ ] Jeder Seiteneffekt der Hooks eines Templates hat einen `pytest-cookies`-Test, der den resultierenden Zustand prüft (Datei vorhanden, Datei nicht vorhanden, `pre-commit`-Install-Zustand) und fehlschlägt, wenn dieser Seiteneffekt aus dem Hook entfernt wird; kein Test nimmt das gedruckte Banner als Beleg für ein Hook-Outcome
- [ ] Die Test-Suite jedes Templates rendert das Template zweimal mit identischen Variablen und prüft auf identische Trees, oder das Template hält fest, warum es keinen solchen Test hat
- [ ] Jeder `pre_prompt.py`-, `pre_gen_project.py`- und `post_gen_project.py`-Hook im Portfolio führt nur die Operationen aus, die §Hook-Kontrakt ihm erlaubt; verifizierbar durch ein Reviewer-Audit der Hook-Bodies (keine Netzwerkaufrufe, keine Dep-Installs, keine Out-of-tree-Writes, kein Shell-Prozess mit Seiteneffekten in `pre_prompt.py`, kein Schreiben in den Projekt-Tree und eine klare Fehlermeldung samt `sys.exit(1)` bei ungültiger Eingabe in `pre_gen_project.py`, kein `git remote add` oder `git push` in `post_gen_project.py`)
- [ ] Jeder Hook bleibt unter etwa 100 Zeilen Python, oder das Template hält fest, warum ein längerer nötig ist
- [ ] Kein Hook ruft das Skill-Tool auf; wo das `post_gen_project.py`-Banner eines Templates den Operator auf die Audience-Identifikation verweist, nennt es das `audience-identify`-Skill als nächsten Schritt und druckt den Verweis nur
- [ ] Jedes gerenderte Projekt liefert einen `AUDIENCES.md`-Stub oder einen `## Audiences`-README-Abschnitt aus, sodass der Audience-Identifikations-Flow zur Generierungs-Zeit startet
- [ ] Das gerenderte `Taskfile.yml` jedes Templates ist konform zu `spec/project/taskfile/` und aus den dort ausgelieferten `templates/` abgeleitet; es stellt `install`, `lint` und `test` bereit, dazu `docs`, wenn Docs ausgeliefert werden, und `release`, wenn der Release-Flow verdrahtet ist, und jedes Target nutzt die projekt-lokale Toolchain auch dort, wo keine globale Kopie des Tools installiert ist
- [ ] Wo `nolte/taskfiles` einen geteilten Belang mit einem lauffähigen Target abdeckt, bindet das gerenderte `Taskfile.yml` dieses Target ein oder das Template hält fest, warum nicht, und jedes eingebundene Target, an das es delegiert, existiert und läuft im gerenderten Projekt. Ein Template, das keinen Remote-Include rendert, erfüllt das Kriterium weiterhin, wo der Ref, den es pinnen würde, kein nutzbares Target bereitstellt
- [ ] Ein Template, das `nolte/taskfiles`-Includes rendert, pinnt sie über eine einzige Basis-Variable mit explizitem Ref und rendert einen CI-Workflow, der `TASK_X_REMOTE_TASKFILES=1` setzt und jedes Target mit `task --yes` aufruft; verifizierbar durch eine `pytest-cookies`-Assertion, die davon abhängt, ob das gerenderte Taskfile einen `includes:`-Block trägt
- [ ] Kein Template im Portfolio rendert ignorierbaren Working-Tree-State (`.venv/`, `node_modules/`, `__pycache__/`, `.pytest_cache/`, Build-Artefakte), Editor-spezifische Konfiguration außerhalb der Portfolio-Konvention, User-spezifische Pfade oder Credentials irgendwelcher Form, Beispiel- und Test-Dateien eingeschlossen; Secrets erscheinen nur als Platzhalter in `.env.example` oder einem Äquivalent; verifizierbar durch eine `pytest-cookies`-Assertion über den gerenderten Tree
- [ ] In jedem gerenderten Projekt beschreibt die Dokumentation nur Dateien und Features, die das Rendering enthält, `LICENSE` trägt den SPDX-Bezeichner und den Copyright-Holder dieses Projekts, und ein `CHANGELOG.md` listet, sofern vorhanden, kein Release auf, das das Projekt nicht ausgeliefert hat
- [ ] Das `README.md` am Root jedes Template-Repositories benennt, was das Template rendert, die `cookiecutter.json`-Variablen, die optionalen Features mit ihren Toggles und den Post-Generation-Banner-Output, verlinkt diese Spec und deklariert `cookiecutter-template-author` als kanonisches Authoring-Tool; ein Template mit mehr als etwa 20 Variablen liefert zusätzlich eine `docs/` MkDocs-Site aus oder hält fest, warum nicht
- [ ] Der `cookiecutter-template-author`-Agent zitiert in seinem Body diese Spec als normative Quelle, statt die Anforderungen zu wiederholen
- [ ] Der `cookiecutter-template-author`-Agent liest sein Spec-Korpus aus dem aufrufenden Repository, sobald dieses diese Spec enthält, liest andernfalls, und nur dann, diese Spec und das gesamte gebundene Korpus aus der Kopie des installierten `nolte-shared`-Plugins, mischt beide nie in einem Lauf (ein fortgesetzter Lauf behält seine Quelle), nennt in jedem Bericht die verwendete Quelle (bei der Plugin-Kopie samt Plugin-Version) und listet Themen des gebundenen Korpus auf Aufruferseite auf, die ein Lauf mit der Plugin-Kopie nicht verwendet hat
- [ ] Fehlt in der gewählten Quelle eine benötigte Spec, hält der `cookiecutter-template-author`-Agent an und meldet die fehlende Spec; keine Regel, die er anwendet, stammt aus der anderen Quelle, einem anderen Spec-Stand oder Trainingswissen

## Offene Fragen

_Alle zuvor zurückgestellten offenen Fragen wurden am 2026-06-06 entschieden: jeder vorläufige Default ist nun die geltende Regel. Die Einzelentscheidungen und Begründungen sind in der Git-Historie erhalten (Entscheidungslog, 2026-06-06)._

## Quellen
<!-- Autoritative externe Referenzen, gegen die die obigen Anforderungen validiert wurden (≥2 unabhängige Quellen pro Aussage). -->
- Cookiecutter-Dokumentation (cookiecutter.readthedocs.io) — kanonische Referenz für den Hook-Lifecycle (`pre_prompt.py` / `pre_gen_project.py` / `post_gen_project.py`) und die `cookiecutter.json`-Variablenform
- `pytest-cookies`-Dokumentation (github.com/hackebrot/pytest-cookies) — kanonische Referenz für die Test-Harness-Fixtures, die den gerenderten Output prüfen
- `spec/project/project-structure/`, `spec/project/pull-request-workflow/`, `spec/project/branching-model/`, `spec/project/release-automation/`, `spec/project/release-skill-layer/`, `spec/project/audience-identification/`, `spec/project/workflow-health/`, `spec/project/github-issue-templates/` — die Portfolio-Specs, aus denen diese Spec Anforderungen hebt
- Aktueller Body des cookiecutter-template-author-Agents (`agents/cookiecutter-template-author.md`) — die De-facto-Anforderungsliste, die diese Spec in eine normative Form ratifiziert
