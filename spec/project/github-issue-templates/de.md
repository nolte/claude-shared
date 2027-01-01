# GitHub-Issue-Templates

Status: draft

## Context

GitHub-Repositorys im nolte-Portfolio decken sehr unterschiedliche Projekttypen ab — Claude-Code-Plugins (Skills, Agents, Specs), Python-Anwendungen (zum Beispiel kamerplanter), CLIs, Bibliotheken, reine Dokumentations-Repos. Ein einziges generisches "bug report"-/"feature request"-Template liefert Triage und Beitragenden zu wenig Kontext: Ein Bug in einem Claude-Plugin braucht die Plugin-Version und den betroffenen Skill-Namen; ein Bug in kamerplanter braucht das Kamera-Modell, die Firmware-Version und den fehlschlagenden Pflanzschritt. Ohne projektspezifische Fragen landen Issues unterspezifiziert und der Triage-Aufwand steigt.

Die `project-structure`-Spec lässt diese Lücke explizit offen: Community-Health-Dateien (Issue-Templates, CODEOWNERS) sind noch nicht vorgeschrieben. Diese Spec schließt die Issue-Template-Hälfte dieser Lücke und definiert eine Methodik — kein fixes Template — die ein nachgelagerter Skill auf ein beliebiges Repo anwenden kann, um die für den Projekttyp passenden Templates zu erzeugen.

Leser: Autoren des nachgelagerten Skills, das projekttyp-spezifische Issue-Templates generiert, Reviewer, die die Template-Passung prüfen, sowie die Betreuer und Beitragenden, die die von diesen Templates geformten Issues triagieren.

## Goals

- Wiederholbares Verfahren definieren, um projektspezifische Issue-Templates aus dem Projekttyp und dem Audience-Profil eines Repos abzuleiten.
- Eine Mindestbasis festlegen (welche Template-Arten jedes Repo ausliefern MUSS [MUST]) und eine strukturierte Möglichkeit, projektspezifische Felder darüber hinaus zu ergänzen.
- Auf GitHub Issue Forms (YAML) standardisieren, damit Triage-Daten strukturiert, validiert und abfragbar sind, statt Fließtext.
- Genug Detail bereitstellen, damit ein Skill Templates für ein frisches Repo scaffolden und Templates für ein bestehendes Repo inkrementell aktualisieren kann, ohne dass ein Mensch jede Datei einzeln autort.
- Im Einklang mit der `audience-identification`-Spec bleiben — Issue-Templates sind ein Dokumentationsartefakt, das auf identifizierte Zielgruppen (Reporter, Triager, Maintainer) gerichtet ist.

## Non-Goals

- Pull-Request-Templates. Dafür ist `pull-request-workflow` zuständig.
- Konkrete Templates für jeden denkbaren Projekttyp autoren. Diese Spec definiert die *Methode*; die Templates selbst werden je Repo scaffoldet.
- Discussion-Templates (`.github/DISCUSSION_TEMPLATE/`). Out of Scope; kann eine Folge-Spec werden.
- Lokalisierung der Issue-Templates. Die GitHub-Issue-UI ist in der Praxis englisch; Templates bleiben unabhängig von der Dokumentationssprache des Repos auf Englisch.
- CODEOWNERS, SECURITY.md, SUPPORT.md. Werden separat unter den Open Questions von `project-structure` geführt. Die Zuständigkeit für Community-Health-Dateien teilt sich dreifach auf: Issue-Templates gehören hierher, Pull-Request-Templates zu `pull-request-workflow` und CODEOWNERS / SECURITY.md / SUPPORT.md zu `project-structure`.

## Requirements

### Ablage und Format

- **MUSS [MUST]** jedes Issue-Template unter `.github/ISSUE_TEMPLATE/` im Repo-Root ablegen.
- **MUSS [MUST]** GitHub Issue Forms (`.yml`, Top-Level-Schlüssel `name`, `description`, `body`, optional `title`, `labels`, `assignees`, `projects`, `type`) für jedes Template verwenden, das strukturierte Information abfragt [R1], [R4], [R5]. Freiform-Markdown-Templates (`.md`) sind rein informativen Stubs vorbehalten und **SOLLTEN NICHT [SHOULD NOT]** sonst eingesetzt werden.
- **MUSS [MUST]** eine `.github/ISSUE_TEMPLATE/config.yml` mit mindestens `blank_issues_enabled: false` enthalten, sofern der Projekttyp Blank-Issues nicht explizit erlaubt [R3], [R4].
- **MUSS [MUST]** alle Template-Inhalte in Englisch halten, unabhängig von der Dokumentationssprache des Repos, weil die GitHub-Issue-UI nicht übersetzt.

### Basis-Templates

Jedes Repo **MUSS [MUST]** mindestens ausliefern:

- **`bug_report.yml`** — erfasst beobachtetes vs. erwartetes Verhalten, Reproduktionsschritte, Umgebung.
- **`feature_request.yml`** — erfasst die vorgeschlagene Änderung, das dahinterliegende User-Bedürfnis und die geprüften Alternativen.

Repos **SOLLTEN [SHOULD]** weitere Templates nur ergänzen, wenn die Audience-Analyse oder der Projekttyp sie tragend macht. Häufige Ergänzungen:

- `documentation.yml` — für Repos, deren primäres Liefer-Artefakt Dokumentation ist oder deren Doku schwer wiegt.
- `question.yml` — nur wenn GitHub Discussions nicht aktiv sind; sonst über `config.yml` an Discussions weiterleiten.
- `chore.yml` / `maintenance.yml` — für Repos mit häufigen Dependency- oder Housekeeping-Issues.
- `spec_finding.yml`: für ein Repository, das portfolioweite Specs hält. Es erfasst eine Fehlerform oder Lücke, die **in einem anderen Repository gemessen** wurde, und füllt das Spec-Finding-Label des Repositories vor. Das Label ist nicht kosmetisch: `spec/project/continuous-improvement/` §„Portfoliolücken-Schließung" zählt diese offenen Issues als Lückensignal, und eine Hälfte seines Detektors liest dieses Label. Ein ohne Label eingereichtes Finding zählt weiterhin über die andere Hälfte, aber nur, wenn sein Body zufällig das andere Repository nennt — was zwei der fünf Bodies des Korpus, das die Regel motivierte, nie tun (`nolte/claude-shared#649`).

### Projekttyp-getriebene Ableitung

Ein Template-erzeugender Skill **MUSS [MUST]** dieses Ableitungsverfahren in der angegebenen Reihenfolge ausführen:

1. **Projekttyp identifizieren.** Das Repository inspizieren und klassifizieren. Vorgeschlagene Signale (nicht abschließend):
   - Claude-Code-Plugin → `.claude-plugin/plugin.json` vorhanden, `skills/` und/oder `agents/` vorhanden.
   - Python-Anwendung → `pyproject.toml` mit Anwendungs-Entrypoint, ohne Bibliotheks-Distributions-Metadaten.
   - Python-Bibliothek → `pyproject.toml` mit deklariertem distributablen Paket.
   - Node-/TypeScript-Bibliothek oder -App → `package.json` mit `main` / `exports` (Bibliothek) versus `bin` / `scripts.start` (App).
   - CLI-Tool → deklarierter CLI-Entrypoint in `pyproject.toml` / `package.json` / `Cargo.toml`.
   - Reines Doku-Repo → `mkdocs.yml`, `docusaurus.config.*` oder Vergleichbares vorhanden, kein Anwendungscode.
2. **Audience-Profil auflösen.** Existiert bereits ein Audience-Artefakt nach `audience-identification`, dieses lesen; sonst zuerst den `audience-identify`-Skill auf das Repo anwenden. Issue-Templates werden für die *Reporter*- und die *Triager*-Audience geschrieben; beide müssen identifiziert sein.
3. **Triage-Fragen ableiten.** Für jedes Basis-Template plus etwaige projekttyp-spezifische Zusätze die Fragen auflisten, die ein Triager innerhalb von fünf Minuten nach Eingang des Issues stellen wird. Diese Fragen werden zu Pflichtfeldern, außer auf `feature_request.yml`, wo die Pflichtfeld-Obergrenze aus §Feld-Hygiene gilt und jede weitere Triage-Frage ein optionales Feld wird. Beispiele:
   - Claude-Plugin-Bug: welcher Skill oder Agent, Plugin-Version, Claude-Code-Version, Kommando-Transkript.
   - Python-Anwendungs-Bug: OS, Python-Version, Installationsmethode, Kommando / Transkript, Traceback.
   - Bibliotheks-API-Bug: Bibliotheks-Version, minimaler Reproduzierer, Runtime-Version.
   - Anwendungs-Feature: welches User-Goal es bedient, welches Audience-Segment, geprüfte Alternativen.
4. **Fragen als Issue-Forms-Komponenten kodieren.** Die einfachste Komponente verwenden, die passt [R2], [R4], [R5]:
   - Kurzer String → `input`.
   - Langer Freitext → `textarea` (mit `render: shell` für Logs / Tracebacks).
   - Eine-aus-vielen → `dropdown` mit den tatsächlich gültigen Werten, kein "Other / please specify".
   - Mehrere-aus-vielen → `checkboxes`.
   - Bestätigungsgates (Code of Conduct, Suchprüfung) → `checkboxes` mit `required: true`.
5. **Labels und Assignees setzen.** `labels:` aus der Label-Taxonomie des Projekts vorbelegen (häufig `.github/labels.yml` oder Probot `settings.yml`). `assignees:` nur dann vorbelegen, wenn das Repo einen stabilen Triage-Owner hat.
   Ein Template, dessen Issues von einer Portfolio-Regel gezählt werden, **MUSS [MUST]** das Label vorfüllen, das diese Regel liest, statt es der einreichenden Person zu überlassen. Ein Label, an das sich jemand erinnern muss, führt genau den menschlichen Schritt wieder ein, den die zählende Regel beseitigen soll. Das Label setzt voraus, dass es im Repository existiert, denn GitHub verwirft ein vorbelegtes Label, das dort fehlt, stillschweigend [R1].
6. **Den Chooser verdrahten.** `.github/ISSUE_TEMPLATE/config.yml` mit `contact_links` für externe Ziele (Discussions, Support-Forum, Security-Policy) ergänzen, damit der Chooser sie neben den Templates anzeigt. Ein Security-`contact_link` ist **ERFORDERLICH [REQUIRED]**: Solange `project-structure` keinen `SECURITY.md`-Ort spezifiziert, auf GitHub Private Vulnerability Reporting zeigen; sobald dieser Ort spezifiziert ist, stattdessen auf die `SECURITY.md` des Repos zeigen.
7. **Die angewendete Ableitung festhalten.** Die angewendete Ableitung **MUSS [MUST]** als YAML-Kommentarblock am Anfang der `config.yml` festgehalten werden (Projekttyp, Pfad + Datum des Audience-Artefakts, Liste der generierten Templates, Audience-Set-Bezeichner), damit ein erneuter Lauf sie inline wieder lesen kann.

### Feld-Hygiene

Bug-Reports und Feature-Requests teilen sich denselben Speichermechanismus (`.github/ISSUE_TEMPLATE/*.yml` als Issue Forms), aber sie **DÜRFEN NICHT [MUST NOT]** dasselbe Strenge-Profil bei den Feldern teilen. Bug-Reports tragen triage-kritische strukturierte Daten und sind bewusst streng; Feature-Requests brauchen Raum für unscharf formulierte Ideen und sind bewusst nachgiebig. Die Regeln darunter teilen sich entsprechend auf.

#### Gemeinsam für jedes Template

- **MUSS [MUST]** auf jedem Template eine Suchen-vor-Anlegen-Bestätigung enthalten (ein einzelner Pflicht-`checkboxes`-Eintrag, der auf den Issue-Tracker verweist).
- **DARF NICHT [MUST NOT]** ein öffentliches Security-Vulnerability-Issue-Form ausliefern; Security-Meldungen über `config.yml` `contact_links` privat leiten (GitHub Private Vulnerability Reporting oder `SECURITY.md`).
- **SOLLTE [SHOULD]** jedes Template unter zehn Komponenten halten; längere Formulare senken die Abschlussrate.
- **KANN [MAY]** den Issue-Titel über den Top-Level-Schlüssel `title:` des Forms vorbelegen, wenn der Projekttyp eine strikte Titel-Konvention hat (zum Beispiel `[bug] <area>: <summary>` oder `[feat] <summary>`).

#### Bug-Reports: Bewusst streng

- **MUSS [MUST]** jedes Feld, das Triager vor jeder Aktion brauchen, mit `validations: required: true` markieren.
- **SOLLTE NICHT [SHOULD NOT]** ein Freitext-"additional context"-Feld als einziges strukturiertes Feld haben — mindestens ein strukturiertes Feld pro Template muss triage-kritische Daten erfassen.
- **KANN [MAY]** `dropdown` und `checkboxes` großzügig nutzen, um konkrete operative Auswahlen (Installationsmethode, Runtime, OS) aufzuzählen, damit Triage über die Werte filtern kann.

#### Feature-Requests: Bewusst nachgiebig

Ein Feature-Request kommt oft als halbgegorener Gedanke an, der Raum für Diskussion und Verfeinerung braucht, bevor er sich auf eine Form festlegt. Strikte Pflichtfeld-Gates schrecken vom Einreichen ab und erzwingen frühzeitige Festlegung auf eine Lösung; die Spec biased Feature-Templates daher in Richtung Offenheit:

- **MUSS [MUST]** die Anzahl der Pflichtfelder auf `feature_request.yml` bei höchstens zwei halten: die Suchen-vor-Anlegen-Bestätigung plus genau ein inhaltliches Eingabefeld.
- **MUSS [MUST]** für das inhaltliche Pflicht-Eingabefeld ein `textarea` verwenden (kein `dropdown`, kein `checkboxes`), damit der Reporter die Idee in eigenen Worten ausdrücken kann, statt aus einer vordefinierten Taxonomie zu wählen.
- **DARF NICHT [MUST NOT]** vom Reporter verlangen, aus einer geschlossenen Taxonomie zu wählen (Severity, Priority, Target-Release, Milestone, Owner). Das sind Triage-Entscheidungen, die Maintainer nach dem Lesen des Issues treffen, nicht der Reporter beim Anlegen.
- **SOLLTE [SHOULD]** projekttyp-spezifische Zusatzfelder (Target-Artefakt, Audience-Segment, Scope-Hinweis, …) als optionale Felder offenlegen statt als verpflichtend, selbst wenn dasselbe Feld auf der zugehörigen `bug_report.yml` verpflichtend wäre.
- **SOLLTE [SHOULD]** höchstens ein optionales `textarea` für zusätzlichen Kontext anbieten statt drei separater optionaler Felder ("Alternativen", "Screenshots", "frühere Diskussion") — weniger leere Felder hält das Formular scannbar und signalisiert, dass der Reporter Maintainer keinen ausgereiften Vorschlag schuldet.

### Skill-Kontrakt

Ein nachgelagerter Skill, der diese Spec anwendet, **MUSS [MUST]**:

- den Projekttyp gemäß dem obigen Verfahren erkennen.
- das Audience-Artefakt vor dem Generieren von Templates lesen oder erzeugen.
- seine Ableitung (Projekttyp, Audiences, gewählte Template-Arten, projektspezifische Felder **und das Strenge-Profil pro Template**) dem Nutzer offenlegen, bevor Dateien geschrieben werden.
- `.github/ISSUE_TEMPLATE/*.yml` und `.github/ISSUE_TEMPLATE/config.yml` gemeinsam schreiben — niemals einen halbkonfigurierten Stand zurücklassen.
- vor dem Schreiben von `feature_request.yml` validieren, dass nicht mehr als die Such-Bestätigung plus ein inhaltliches Feld `required: true` sind und dass das inhaltliche Pflichtfeld ein `textarea` ist; den Schreibvorgang abbrechen, wenn eine der Bedingungen verletzt ist.
- wieder ausführbar sein: ein erneuter Lauf auf einem Repo, das bereits Templates hat, **MUSS [MUST]** Drift erkennen (geänderter Projekttyp, neue Audiences, fehlende Pflichtfelder, **oder eine `feature_request.yml`, die Pflichtfelder über das Limit hinaus angesammelt hat**) und einen Diff anbieten, statt still zu überschreiben.

## Akzeptanzkriterien

- [ ] Ein nach dieser Spec auditiertes Repo besitzt `.github/ISSUE_TEMPLATE/config.yml` mit explizit gesetztem `blank_issues_enabled`.
- [ ] Ein nach dieser Spec auditiertes Repo besitzt mindestens `bug_report.yml` und `feature_request.yml` als Issue Forms.
- [ ] Jedes Pflichtfeld eines Bug-Templates lässt sich auf eine in Schritt 3 des Ableitungsverfahrens identifizierte Triage-Frage zurückführen.
- [ ] Jedes Template enthält eine verpflichtende Suchen-vor-Anlegen-Bestätigung.
- [ ] `feature_request.yml` trägt insgesamt höchstens zwei Pflichtfelder (Suchen-vor-Anlegen-Bestätigung + ein inhaltliches Feld).
- [ ] Das primäre inhaltliche Pflichtfeld in `feature_request.yml` ist ein `textarea`, kein `dropdown` und kein `checkboxes`.
- [ ] `feature_request.yml` verlangt kein Feld aus einer geschlossenen Taxonomie als Pflichtangabe (Severity, Priority, Target-Release, Milestone, Owner).
- [ ] Für ein Claude-Plugin-Repo fragt das Bug-Template nach Plugin-Version und betroffenem Skill oder Agent.
- [ ] Für ein Anwendungs-Repo (zum Beispiel kamerplanter) fragt das Bug-Template nach der für die Anwendung spezifischen Laufzeitumgebung (OS, Python- / Runtime-Version, gegebenenfalls relevante Hardware).
- [ ] Kein Template nutzt das Markdown-Format (`.md`), außer es handelt sich um einen rein informativen Stub.
- [ ] Die angewendete Ableitung (Projekttyp, Pfad + Datum des Audience-Artefakts, Liste der generierten Templates, Audience-Set-Bezeichner) ist als YAML-Kommentarblock am Anfang der `config.yml` festgehalten, wo der Skill sie beim nächsten Lauf wieder liest.
- [ ] Ein erneuter Lauf des Generators auf einem Repo, das bereits konform ist, erzeugt keinen Diff.
- [ ] Hat ein Repository, das portfolioweite Specs hält, ein Template für ein in einem anderen Repository gemessenes Finding ergänzt, füllt dieses Template das Label vor, das die zählende Regel in `spec/project/continuous-improvement/` liest

## Referenzen

Die Quellenklassen sind gemäß `spec/claude/research-triangulate/` ausgewiesen. Abrufdatum jeder Quelle: 2026-12-12.

- [R1] *Syntax for issue forms* (GitHub Docs, **Primär**): Pflicht-Top-Level-Schlüssel `name`, `description`, `body`; optional `assignees`, `labels`, `title`, `type`, `projects`; ein vorbelegtes Label, das im Repository nicht existiert, wird nicht hinzugefügt: <https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms>
- [R2] *Syntax for GitHub's form schema* (GitHub Docs, **Primär**, derselbe Ursprung wie R1): Elementtypen `markdown`, `textarea`, `input`, `dropdown`, `checkboxes`, `upload`; `render` formatiert ein `textarea` als Codeblock; `required` „Only for public repositories": <https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-githubs-form-schema>
- [R3] *Configuring issue templates for your repository* (GitHub Docs, **Primär**, derselbe Ursprung wie R1): `config.yml` in `.github/ISSUE_TEMPLATE`, `blank_issues_enabled`, `contact_links` und die nur für Maintainer sichtbare Blank-Option, die bei Schreibrechten bestehen bleibt: <https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/configuring-issue-templates-for-your-repository>
- [R4] *github-issue-forms.json* und *github-issue-config.json* (`schemastore.org`, **Sekundär**, unabhängiges, von der Community gepflegtes Schema): dieselbe Schlüsselmenge mit `additionalProperties: false`, die Aufzählung der Elementtypen und die Form der `contact_links`-Einträge: <https://www.schemastore.org/github-issue-forms.json>, <https://www.schemastore.org/github-issue-config.json>
- [R5] *Issues forms beta for public repositories* (GitHub Changelog, **Primär**, datiert 2021-06-23): per YAML konfigurierte Issue Forms mit Pflichtfeldern: <https://github.blog/changelog/2021-06-23-issues-forms-beta-for-public-repositories/>
- [R6] *GitHub Issues & Projects – February 18th update* (GitHub Changelog, **Primär**, datiert 2025-02-18): Pflichtfelder auf Issue Forms in privaten Repositories; widerspricht dem Nur-öffentlich-Hinweis aus R2 (§Open Questions): <https://github.blog/changelog/2025-02-18-github-issues-projects-february-18th-update/>

Die Top-Level-Schlüsselmenge und die Elementtypen stützen sich auf drei unabhängige Ursprünge (R1–R3 als einer, R4, R5). *Unverifiziert gemäß `spec/claude/research-triangulate/`: `type`, `projects` und das Verhalten von `config.yml` stützen sich auf zwei unabhängige Ursprünge (R1/R3, R4); eine Suche nach einem dritten am 2026-12-12 blieb ohne Ergebnis.*

## Open Questions

_Alle zuvor zurückgestellten offenen Fragen wurden am 2026-06-06 entschieden: jeder vorläufige Default ist nun die geltende Regel. Die Einzelentscheidungen und Begründungen sind in der Git-Historie erhalten (Entscheidungslog, 2026-06-06)._

- Wird `required: true` auf Issue Forms in privaten und internen Repositories durchgesetzt? Die Form-Schema-Dokumentation von GitHub (R2, gelesen 2026-12-12) sagt „Only for public repositories", während das Changelog vom 2025-02-18 (R6) Pflichtfelder für private Repositories ankündigt. Bis das geklärt ist, ist das Bestätigungsgate nur auf öffentlichen Repositories verlässlich.
