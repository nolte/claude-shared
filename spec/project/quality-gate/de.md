# Quality-Gate

Status: draft
Portfolio-Scope: portfolio

## Kontext
Jedes Repository im Portfolio führt Lint-, Typprüfungs- und Testkommandos in irgendeiner Form aus, aber das Wann, das Was und die Form der Ausgabe divergieren über die Projekte hinweg. Manche Repositories verdrahten alles in ein einziges `task check`-Target; andere erwarten, dass Beitragende sich vier getrennte Kommandos merken; wieder andere laufen Teile des Gates nur in CI und nie lokal. Die Kosten sind zweifach: Beitragende können von ihrem Terminal aus nicht erkennen, ob das Repo auslieferbar ist, und CI wird zum ersten Ort, an dem Fehler auftauchen — was Feedback verlangsamt und Review-Zyklen auf Probleme verbrennt, die ein lokales Gate abgefangen hätte. Diese Spec definiert den Vertrag, den das Gate erfüllen muss, damit dieselbe Invocation überall im Portfolio funktioniert, die Ausgabeform parseable ist und Taskfile-Konventionen (geregelt von `spec/project/taskfile/`, das die kanonischen Target-Namen besitzt, über die dieses Gate aufgerufen wird) plus werkzeugspezifische Ignore-Listen die Details in der Hand behalten.

## Ziele
- Eine beitragende Person in einem beliebigen Portfolio-Repository kann ein erkennbares Gate (ein Taskfile-Target) vor einem Commit, einem PR oder einem Release ausführen und bekommt ein parsebares Pass/Fail-Ergebnis
- Die Zusammensetzung des Gates (Lint + Typprüfung + Tests) ist repository-übergreifend gleich; nur die Werkzeuge wechseln pro Sprache
- Taskfile-Targets bleiben der autoritative lokale Einstiegspunkt — Repository-Konventionen und Ignore-Listen werden nicht von einem höher gelegenen Runner überstimmt
- Die Ausgabe des Gates ist hinreichend deterministisch, dass Diffs des gerenderten Ergebnisses über Läufe hinweg stabil bleiben, damit CI-Logs und PR-Kommentare vergleichbar sind
- Das Gate ist klar abgegrenzt gegen kontinuierliche CI (`workflow-health`) und gegen Security-Scanning (`dependency-audit`); jedes Anliegen besetzt seine eigene Fläche

## Nicht-Ziele
- Die Wahl eines konkreten Linting- / Typechecking- / Testing-Werkzeugs für eine gegebene Sprache (ruff vs. flake8, mypy vs. pyright, vitest vs. jest): das ist eine Entscheidung pro Repository
- Die Definition des Inhalts eines Testsuites oder eines Lint-Regelwerks — diese leben in den eigenen Konfigurationen der Repositories
- Den Ersatz von CI: das Gate ist ein lokal-oder-aufrufbarer Vorab-Check, der spiegelt, was CI ebenfalls laufen lässt; CI bleibt die Quelle der Wahrheit für Merge-Schutz
- Die Deklaration operativer Details des Skills, der das Gate implementiert (`plugins/nolte-engineering/skills/quality-gate/`) — diese können sich ohne Spec-Änderung entwickeln
- Keine Messung, ob eine Fähigkeit den Umfang erreicht, den sie deklariert. Vier in `spec/project/capability-reach-audit/` festgehaltene Defekte gingen durch eben diese Prüfungen, während sie grün waren, denn ein Gerüst, das normal zurückkehrt, besteht einen Linter, eine Typprüfung und seine eigenen Tests. Jenes Audit stellt die Reichweite durch Ausführung fest und läuft nicht hier.

## Anforderungen

### Zusammensetzung
- **MUSS [MUST]** drei Kategorien einschließen, wenn das Repository relevanten Code für jede hat: Lint, Typprüfung, Tests; Kategorien ohne relevanten Code (zum Beispiel Typprüfung in einem reinen Shell-Repo) sind nicht erforderlich
- **MUSS [MUST]** jede Kategorie ausführen, die das Repository tatsächlich besitzt; partielle Gates, die eine Kategorie still weglassen, **DÜRFEN NICHT [MUST NOT]** `pass` berichten
- **MUSS [MUST]** das aggregierte Gate als `task check` bereitstellen; die Pro-Kategorie-Targets (`task lint`, `task test`, `task typecheck`) und die Pro-Unterordner-Targets komponieren hinein. Ein einziger erkennbarer Name über das Portfolio hinweg ist das, was den dokumentierten Aufruf überall identisch macht (§Ziele)
- **SOLLTE [SHOULD]** das Gate aus diesen bestehenden Taskfile-Targets komponieren, statt deren Arbeit zu duplizieren; ein neues Top-Level-Target, das Lint / Typprüfung / Tests neu implementiert, ist redundant
- **KANN [MAY]** das Gate um weitere Kategorien erweitern, wenn die Natur des Repositorys es rechtfertigt (Schema-Validation für ein Daten-Projekt, Helm-Lint für ein Infrastruktur-Projekt); Erweiterungen **MÜSSEN [MUST]** im Taskfile explizit deklariert und in der Ausgabe des Gates sichtbar sein. Wenn die Schema-Validation-Kategorie JSON-Schema-Meta-Validation ausführt, **MUSS [MUST]** sie ein Schema ablehnen, das via `allOf` komponiert und sich zum Schließen seiner Form allein auf `additionalProperties: false` verlässt, weil `additionalProperties: false` unter `allOf` unzuverlässig ist; die Garantie der geschlossenen Form erfordert `unevaluatedProperties: false`
- Coverage-Schwellenprüfung ist **KEINE** erforderliche Gate-Kategorie; sie bleibt ein CI-seitiges Anliegen, damit der lokale und der CI-Lauf die „identisch ausführen"-Invariante (§Invocation-Vertrag) erfüllen, ohne auf jedem lokalen Lauf Coverage-Instrumentierung zu erzwingen. Ein Repository **KANN [MAY]** sie als zusätzliche Kategorie (gemäß der KANN-Erweitern-Regel) in einer eigenen Zeile berichten; wenn es das tut, **MUSS [MUST]** dasselbe Target lokal und in CI identisch laufen
- Wenn die CI eines Repositorys eine Coverage-Schwelle **bereits** als **erforderlichen Status-Check erzwingt**, **SOLLTE [SHOULD]** dieses Repository denselben Coverage-Lauf als Gate-Kategorie bereitstellen (gemäß der KANN-Erweitern-Regel oben), damit das lokale Gate einer beitragenden Person eine Schwellen-Regression aufzeigt, bevor CI es tut — sonst wird Coverage genau die „CI wird zum ersten Ort, an dem Fehler auftauchen"-Kostenstelle, die der §Kontext dieser Spec beseitigen soll. Das macht Coverage **nicht** zu einem Ziel: Die Guide-nicht-Ziel-Haltung von `spec/project/test-pyramid-foundation/` §„Coverage und Suite-Qualitätsmetriken" gilt weiterhin, und dieser Punkt spiegelt nur ein Gate, das das Repository bereits zu erzwingen gewählt hat, damit die „identisch ausführen"-Invariante auch es abdeckt. Wo CI keine Coverage-Schwelle erzwingt, bleibt der Standard (Coverage bleibt aus dem lokalen Gate heraus) unverändert

### Invocation-Vertrag
- **MUSS [MUST]** das Gate identisch vom lokalen Arbeitsplatz und aus CI ausführen — keine Umgebungs-Verzweigung, die eins strenger macht als das andere
- **MUSS [MUST]** Taskfile-Targets respektieren, wenn sie existieren; direkter Werkzeugaufruf ist ein Fallback für Repositories ohne Taskfile, keine Umgehung projektspezifischer Ignore-Listen
- **DARF NICHT [MUST NOT]** repository-lokale Ignore-Regeln (Lint-Ausschlüsse, Coverage-Schwellen) anwenden, die nicht in den eigenen Configs des Repositorys deklariert sind; das Gate führt die Werkzeuge so aus, wie sie das Repository konfiguriert hat
- **SOLLTE [SHOULD]** die drei Kategorien parallel ausführen, wenn das Ökosystem es zulässt; sequentieller Fallback ist akzeptabel, wenn eine Kategorie Eingaben liefert, die eine andere konsumiert (in der Praxis selten)

### Ausgabeform
- **MUSS [MUST]** eine einzige Tabelle mit den Spalten `Check`, `Status`, `Runner`, `Details` produzieren — eine Zeile pro Kategorie — damit Konsumenten das Ergebnis mechanisch parsen können
- **MUSS [MUST]** pro Zeile einen der Status `pass`, `fail`, `skipped`, `timeout` verwenden; keine anderen Werte
- **DARF NICHT [MUST NOT]** `pass` für eine Kategorie berichten, die `skipped` wurde, weil ihr Werkzeug nicht erkannt wurde; `skipped` bleibt in der Ausgabe distinkt
- **MUSS [MUST]** in der Spalte `Runner` genau das Kommando festhalten, das ausgeführt wurde (`task lint`, `ruff check .`, `pnpm lint`), damit der Lauf reproduzierbar ist
- **SOLLTE [SHOULD]** unter der Tabelle einen begrenzten Auszug (≤10 Zeilen) des ersten Fehlers pro `fail`- / `timeout`-Zeile anhängen, damit ein Reviewer triagen kann, ohne neu zu starten
- **MUSS [MUST]** eine Gesamturteilszeile enthalten: grüne Zusammenfassung, wenn jede Zeile `pass` ist, rote Zusammenfassung, die die fehlschlagenden Zeilen nennt, andernfalls, und einen expliziten Hinweis, wenn irgendeine Zeile `skipped` ist

### Timeouts und Fehlerbehandlung
- **MUSS [MUST]** eine begrenzte Zeitüberschreitung pro Kategorie anwenden: Lint ≤ 2 Minuten, Typprüfung ≤ 5 Minuten, Tests ≤ 10 Minuten; ein längeres Timeout ist nur akzeptabel, wenn das Taskfile-Target des Repositorys die längere Laufzeit dokumentiert
- **MUSS [MUST]** ein Timeout als `timeout` berichten, nicht als `fail`; die Unterscheidung ist wichtig, weil ein Timeout ein Triage-Signal ist (Tests hängen vs. Tests schlagen fehl)
- **DARF NICHT [MUST NOT]** eine zeitüberschrittene Kategorie automatisch erneut versuchen; Retry ist eine menschliche Entscheidung, sobald die Grundursache bekannt ist
- **SOLLTE [SHOULD]** den Exit-Code des zugrundeliegenden Werkzeugs in der Spalte `Details` zeigen, damit Konsumenten den Unterschied zwischen „Lint fand 3 Fehler" (Exit 1) und „Lint stürzte ab" (Exit > 1) erkennen

### Auslöser
- **MUSS [MUST]** an drei verschiedenen Punkten ausführbar sein, auch wenn der Aufruf gleich aussieht: (a) ein lokaler Pre-Commit- / Pre-PR-Schritt einer beitragenden Person, (b) CI bei jedem Push auf einen PR-Branch, (c) Release-Gating vor einem Tag; unter `verification: remote` (`spec/portfolio/verification-policy/`) ruft ein Delivery-Lauf Punkt (a) mit dem `fast`-Umfang auf und überlässt die schweren Stufen Punkt (b)
- **SOLLTE [SHOULD]** aus einem Pre-Commit-Hook aufrufbar sein, wenn das Repository pre-commit nutzt; Repositories, die pre-commit nicht nutzen, verlassen sich auf den expliziten Aufruf der beitragenden Person
- **KANN [MAY]** einen `fast`-Scope (Lint + Typprüfung, Tests übersprungen) für den Pre-Commit-Einsatz bereitstellen; ein `fast`-Lauf **MUSS [MUST]** die Tests-Zeile als `skipped` berichten (gemäß §Ausgabeform) und das Gesamturteil **MUSS [MUST]** den übersprungenen Teil vermerken. Ob pre-commit das volle oder das `fast`-Gate aufruft, bleibt eine Entscheidung des Repositorys
- **DARF NICHT [MUST NOT]** das Gate selbst hinter einen CI-only-Runner binden (zum Beispiel einen Self-Hosted-GPU-Runner, der für die Tests nötig wäre); wenn eine Suite tatsächlich nicht lokal laufen kann, wird sie aus dem Gate herausgetrennt und der Split im README des Repositorys dokumentiert

### Erzwungene Lane je Stufe
`spec/project/pull-request-workflow/` §"CI-Gate nach `develop`" besitzt das *Wie* der erforderlichen Status-Checks: deklariert als Code in `.github/settings.yml`, niemals über die GitHub-Oberfläche. Es sagt nicht, *welche* Checks darin stehen müssen. Ein Repository kann jede Regel jenes Abschnitts erfüllen und dabei nichts erzwingen, was das Gate tatsächlich ausführt — und der Deklarations-gegen-Plattform-Audit in `nolte/gh-plumbing` (`reusable-branch-protection-audit.yaml`) bleibt dabei durchgehend grün, weil er die Deklaration gegen das vergleicht, was GitHub erzwingt, und nicht gegen das, was das Repository testet.

Genau diese Lücke schließt dieser Abschnitt. Er ist eine Vollständigkeitsregel über der erforderlichen Menge und steht hier statt in `pull-request-workflow`, weil die Stufen, über die er quantifiziert, die Kategorien des Gates (§Zusammensetzung) und die Teststufen aus `spec/project/test-pyramid-foundation/` sind.

- **MUSS [MUST]** für jede Stufe, die das Gate ausführt, mindestens einen erforderlichen Status-Check für `develop` haben, der diese Stufe ausführt. Eine Stufe ist eine Gate-Kategorie gemäß §Zusammensetzung; wo die Tests des Repositorys gemäß `test-pyramid-foundation` gestuft sind, zählt jede vom Gate ausgeführte Teststufe eigenständig. Eine Lane je Stufe ist die Messlatte; ein Check je Suite ist nicht nötig
- **MUSS [MUST]** einen Check, der eine *andere* Stufe ausführt, als keine Abdeckung für diese Stufe werten. Eine erforderliche Frontend-Build-Lane erzwingt keine Backend-Teststufe, und eine Lint-Lane erzwingt keine von beiden. Behauptet wird die Abbildung von Stufe auf Lane, also **MUSS [MUST]** sie aus der Deklaration lesbar sein: benennt der Kontextname der Lane ihre Stufe nicht, trägt die Deklaration einen Kommentar, der das tut
- **MUSS [MUST]** eine Ausnahme, wenn eine Stufe keine erzwungene Lane hat, direkt neben der Deklaration der erforderlichen Checks in `.github/settings.yml` festhalten, und diese Ausnahme **MUSS [MUST]** sowohl einen Grund als auch die Bedingung tragen, unter der sie zurückgenommen wird. Eine Ausnahme ohne Rücknahmebedingung ist ein dauerhaftes Loch mit einer Entschuldigung daneben
- **DARF NICHT [MUST NOT]** eine Ausnahme für eine Stufe festhalten, die einen Check ausführt, auf den sich das Repository verlässt, um eine bestimmte Defektklasse zu blockieren. Eine Ausnahme sagt „diese Stufe darf zur Merge-Zeit rot sein"; über einem solchen Check gelesen heißt das „diese Defektklasse darf zurückkommen" — das Gegenteil des Grundes, aus dem der Check geschrieben wurde. Ist die Stufe als Ganzes tatsächlich zu instabil zum Erzwingen, wird der Guard in eine eigene Lane getrennt und diese Lane erzwungen, statt dass der Guard in einer ausgenommenen mitfährt
- **MUSS [MUST]** die Rücknahmebedingung für jemand anderen als ihre Autorin prüfbar machen: ein benanntes Issue, ein benannter Defekt oder eine Bedingung, die eine Außenstehende gegen das Repository auswerten kann. „Sobald die Suite stabil ist" ist eine Stimmung, keine Bedingung
- **DARF NICHT [MUST NOT]** eine beratende Lane als erzwungene zählen. Ein Job, der die Stufe ausführt, aber außerhalb der erforderlichen Menge berichtet oder unter `continue-on-error` läuft, kann keinen Merge blockieren — und nur um diese Eigenschaft geht es hier
- **SOLLTE [SHOULD]** die erforderlichen Kontexte nach den Taskfile-Targets benennen, die sie aufrufen, damit die Abbildung von Stufe auf Lane ohne Kommentar lesbar ist
- Ein Repository, dessen CI eine Stufe erzwingt, die das lokale Gate nicht ausführt, hat die umgekehrte Lücke, und §Invocation-Vertrag verbietet sie bereits: das Gate läuft an beiden Orten identisch

Die stärkere Form dieser Regel ist eine Vollständigkeitsprüfung auf Workflow-Ebene, die die Stufen eines fremden Repositorys erkennt und gegen dessen erforderliche Menge hält. Sie ist bewusst zurückgestellt: das Erkennungsprädikat muss sich erst über den Agent `quality-gate-enforcer` über mehrere Repositories hinweg bewähren, bevor es sich lohnt, es in geteilte CI einzufrieren — und ein Detektor, der eine Stufe falsch rät, lässt ein Repository für eine Stufe durchfallen, die es gar nicht hat.

### Abgrenzung
- **MUSS [MUST]** getrennt bleiben von `spec/project/workflow-health/`: workflow-health deckt den kontinuierlichen CI-Zustand über die Zeit ab (Flake-Triage, Trend), das Gate ist das Pass/Fail pro Invocation
- **MUSS [MUST]** getrennt bleiben vom Dependency-/Schwachstellen-Scanning: jenes Scanning hat eine eigene Kadenz und Schweregrad-Skala; das Gate übernimmt dafür keine Verantwortung
- **MUSS [MUST]** unabhängig von `spec/project/release-automation/` bleiben in dem Sinne, dass ein grünes Gate eine Vorbedingung eines Release-Schnitts ist, nicht ein Ersatz für den Release-Workflow
- **MUSS [MUST]** aus `spec/project/test-falsifiability/` abgeleitete Suite-Qualitätssignale (insbesondere den Mutation-Score) aus den Pflicht-Kategorien heraushalten; sie bleiben per Default advisorisch, und ein Repository **KANN [MAY]** einen Mutation-Lauf als zusätzliche deklarierte Kategorie gemäß der MAY-extend-Regel in §Zusammensetzung exponieren — dieselbe Begründung wie beim Coverage-Thresholding-Ausschluss

### Monorepo- und Unterordner-Verhalten
- **MUSS [MUST]** jede Kategorie auf die Unterordner skopieren, die das relevante Manifest tatsächlich besitzen (zum Beispiel `ruff` nur in `backend/`, `eslint` nur in `frontend/`), wenn das Repository ein Monorepo ist; eine monolithische Invocation, die den gesamten Baum durchläuft, würde unbeteiligten Code aufgreifen
- **SOLLTE [SHOULD]** pro Unterordner Taskfile-Targets bereitstellen (`task lint:backend`, `task test:frontend`) neben den aggregierten Targets, damit Beitragende schnell skopieren können
- **MUSS [MUST]** Unterordner-Ergebnisse unter der zugehörigen Kategoriezeile in der Ausgabetabelle aggregieren, statt die Tabelle in eine Zeile pro Unterordner zu explodieren; das Unterordner-Detail gehört in die Spalte `Details`. Dies gilt auch, wenn Unterordner divergierende Sprach-Stacks nutzen — die Lesbarkeit wird durch die Spalte `Details` bedient, nicht durch Zeilen-Explosion

## Akzeptanzkriterien
- [ ] Jedes Repository mit Lint- / Typprüfungs- / Testcode stellt das aggregierte Gate als `task check` bereit, komponiert aus `task lint`, `task test` und `task typecheck`
- [ ] Der dokumentierte Aufruf des Gates ist zwischen dem README des Repositorys und seinem CI-Workflow identisch
- [ ] Die Ausgabetabelle des Gates nutzt den Spaltenvertrag `Check` / `Status` / `Runner` / `Details` über jeden Invocation-Pfad hinweg
- [ ] Kein Repository berichtet das Gate als `pass`, während es eine Kategorie, für die es relevanten Code besitzt, still überspringt
- [ ] Das Gesamt-Timeout-Budget des Gates pro Kategorie überschreitet nicht die Grenzen aus §Timeouts, oder das Taskfile-Target dokumentiert eine längere Laufzeit ausdrücklich
- [ ] Monorepos skopieren jede Kategorie auf den besitzenden Unterordner (nicht den Repo-Root) und stellen mindestens ein aggregiertes Taskfile-Target bereit, das jeden Unterordner abdeckt
- [ ] Das README des Repositorys nennt das Gate-Target und die erwartete Ausgabeform, damit neue Beitragende es an ihrem ersten Tag reproduzieren können
- [ ] Ein Repository, dessen CI eine Coverage-Schwelle als erforderlichen Status-Check erzwingt, stellt denselben Coverage-Lauf als lokale Gate-Kategorie bereit, damit eine Schwellen-Regression lokal auffindbar ist, bevor sie CI erreicht
- [ ] Jede Stufe, die das Gate ausführt, hat mindestens einen erforderlichen Status-Check für `develop` in `.github/settings.yml` deklariert — oder eine neben dieser Deklaration festgehaltene Ausnahme mit Grund und Rücknahmebedingung
- [ ] Für jeden deklarierten erforderlichen Kontext ist die von ihm ausgeführte Stufe aus dem Namen oder einem danebenstehenden Kommentar lesbar, sodass die Abbildung von Stufe auf Lane ohne Öffnen des Workflows prüfbar ist
- [ ] Keine Stufe gilt als erzwungen aufgrund einer Lane, die außerhalb der erforderlichen Menge berichtet oder unter `continue-on-error` läuft
- [ ] Keine Ausnahme deckt eine Stufe ab, die einen Check ausführt, auf den sich das Repository zum Blockieren einer Defektklasse verlässt; sitzt ein solcher Check in einer instabilen Stufe, bekommt er stattdessen eine eigene erforderliche Lane
- [ ] Die Rücknahmebedingung jeder Ausnahme benennt ein Issue oder eine Bedingung, die auch andere als ihre Autorin auswerten können
- [ ] Der Skill `plugins/nolte-engineering/skills/quality-gate/` ruft zuerst die Taskfile-Targets des Repositorys auf und fällt nur dann auf native Werkzeug-Erkennung zurück, wenn kein passendes Target existiert

## Offene Fragen
_Derzeit keine._

## Quellen

Die JSON-Schema-Meta-Validierungs-Aussage in §Zusammensetzung (dass `additionalProperties: false` unter `allOf` unsolide ist und die Closed-Shape-Garantie `unevaluatedProperties: false` erfordert) ist eine Author-Time-externe Aussage, trianguliert gemäß `spec/claude/research-triangulate/` §"Author-Time-Aussagen" (Author-Time-Stufe: mindestens drei unabhängige Quellen, Primary-first geordnet). Abrufdatum für jede Quelle unten: 2026-07-24.

- **`additionalProperties: false` erkennt nur Properties im selben Subschema und kann daher eine über `allOf`/`$ref` zusammengesetzte Form nicht schließen; `unevaluatedProperties: false` (eingeführt in draft 2019-09) ist das Keyword, das die Form über die Komposition hinweg schließt**: JSON Schema, „Understanding JSON Schema"-Objekt-Referenz („additionalProperties only recognizes properties declared in the same subschema as itself" und kann das Erweitern eines Schemas via Combining-Keywords wie `allOf` einschränken, während `unevaluatedProperties` in Subschemata deklarierte Properties erkennt) (Primary), `https://json-schema.org/understanding-json-schema/reference/object`; Learn JSON Schema, die `additionalProperties`-Referenz (2020-12) mit Querverweis auf `unevaluatedProperties` (Secondary), `https://www.learnjsonschema.com/2020-12/applicator/additionalproperties/`; Simon Mikulcik, „Bulletproof Your Input Validation: Understanding unevaluatedProperties" („additionalProperties ... only knows about its siblings"; die Lösung ist „add `unevaluatedProperties: false`") (Secondary), `https://medium.com/@smikulcik/bulletproof-your-input-validation-understanding-unevaluatedproperties-c6e7a0eb6ddd`
