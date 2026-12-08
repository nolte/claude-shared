# Claude-Skill-Autorenschaft

Status: draft

## Kontext
Das Repository claude-shared sammelt wiederverwendbare Claude-Code-Skills und -Agents, die von nachgelagerten Projekten genutzt werden. Ein Skill hat zwei Ausprägungen: eine **Quell-Form** in diesem Repository (im `skills/`-Ordner des besitzenden Plugins: `skills/` im Repository-Wurzelverzeichnis für `nolte-shared`, `plugins/<plugin>/skills/` für jedes andere Plugin) und eine **Laufzeit-Form** in einem konsumierenden Projekt, aus der Claude Code den Skill tatsächlich lädt. Der einzige unterstützte Verteilungsweg für die Laufzeit ist der Claude-Code-Plugin-Mechanismus: Dieses Repository ist ein Claude-Code-Plugin-Monorepo (jedes Plugin mit eigener `.claude-plugin/plugin.json`, alle in einem Marketplace-Katalog gelistet), und konsumierende Projekte erhalten einen Skill, indem sie das Plugin installieren, dem er gehört. Ohne einheitliche Form und einen einzigen Verteilungspfad driften Skills in Benennung, Trigger-Beschreibungen und interner Struktur auseinander, und Konsumenten landen bei ad-hoc Kopien oder Symlinks, die mit der Zeit divergieren. Diese Spezifikation definiert, wie neue Skills erstellt werden, wie sie verteilt werden und woran sich bestehende Skills halten müssen.

Für eine konsolidierte artefaktübergreifende Referenz jedes Skill- und Agent-Frontmatter-Feldes, seiner Provenienz (portabler Claude-Code-Standard gegenüber nolte-lokaler Erfindung) und seines normativen Owners siehe `spec/claude/skill-agent-frontmatter/`. Diese Referenz bildet ab und verweist auf diese Spec zurück; sie wiederholt die Regeln hier nicht.

Leser: Autoren, die einen Skill in einem der Plugins dieses Repositorys erstellen oder umgestalten, Reviewer, die ein Skill gegen seine On-Disk-Form und seinen Distributionsweg prüfen, sowie die konsumierenden Projekte, die Skills über den Plugin-Marktplatz installieren.

## Ziele
- Jeder Skill hat dieselbe vorhersehbare Form auf der Festplatte
- Skills sind für Claude über präzise, trigger-orientierte Beschreibungen auffindbar
- Skills sind portabel über jedes Projekt, das claude-shared konsumiert, ohne versteckte Abhängigkeiten
- Autoren haben eine klare Checkliste und ein Template als Startpunkt

## Nicht-Ziele
- Einrichtung nachgelagerter Projekte und `.claude/`-Konfiguration jenseits der Plugin-Installation
- Vorgabe konkreter Skill-Inhalte jenseits struktureller Regeln
- Die konkrete Marketplace- / Plugin-Installations-UX von Claude Code (wird von Claude Code selbst verantwortet, nicht von diesem Repository)
- Plugin-Level-Schnittführung — wann eine Capability in dieses Plugin gegenüber einem separaten gehört und wie das Plugin überschaubar bleibt, während seine Skill-Anzahl wächst (abgedeckt durch `plugin-scoping`)
- Die Skill-vs-Agent-Format-Entscheidung — ob eine gegebene Capability ein Skill oder ein Agent sein soll (abgedeckt durch `skill-vs-agent`)

## Anforderungen

### Struktur
- **MUSS [MUST]** als Ordner mit dem Namen `<name>/` angelegt werden, wobei `<name>` ASCII-Kebab-Case ist
- **MUSS [MUST]** eine `SKILL.md` im Wurzelverzeichnis des Skill-Ordners enthalten
- **MUSS [MUST]** YAML-Frontmatter in `SKILL.md` mit den Feldern `name` und `description` enthalten
- **MUSS [MUST]** `name` exakt auf den Ordnernamen setzen
- **MUSS [MUST]** eine `description` schreiben, die konkrete Nutzer-Trigger benennt statt abstrakter Fähigkeiten, damit Claude zuverlässig über den Aufruf entscheiden kann
- **MUSS [MUST]** Anweisungen innerhalb von `SKILL.md` aus Token-Effizienzgründen auf Englisch halten; der Skill darf Claude weiterhin anweisen, dem Nutzer in dessen Sprache zu antworten
- **MUSS [MUST]** in sich geschlossen sein — unterstützende Artefakte (Templates, Referenzen, Beispiele) liegen innerhalb des Skill-Ordners
- **KANN [MAY]** ein optionales `tags`-Feld im YAML-Frontmatter enthalten: eine Liste von kleingeschriebenen ASCII-Kebab-Case-Strings, jeder ≤30 Zeichen, mit höchstens 5 Einträgen; Tags liefern thematische Gruppierung, damit Katalog (`skill-agent-catalog`) und Peer-Cluster-Abgleich (`skill-vs-agent` §Portfolio-weite Konsistenz) nach Thema durchstöbert werden können
- **DARF NICHT [MUST NOT]** einen `tags`-Eintrag deklarieren, der mit `_` (Unterstrich) beginnt; das Unterstrich-Präfix ist für vom Katalog-Generator emittierte Auto-Tags wie `_translation-pending` reserviert
- **MUSS [MUST]** ein `phase`-Feld im YAML-Frontmatter enthalten, dessen Wert genau ein Identifier aus dem Acht-Werte-Vokabular ist, das in `skill-agent-catalog` §Phasen-Klassifikation deklariert ist (`vision`, `plan`, `design`, `build`, `review`, `quality`, `close-release`, `cross-cutting`); der Katalog-Generator lässt den Doku-Build scheitern, wenn `phase` fehlt oder außerhalb des Vokabulars liegt
- **KANN [MAY]** ein optionales `summary`-Feld sowie pro zusätzlicher Doku-Sprache ein `summary_<lang>`-Feld enthalten; beide sind kurze (≤200 Zeichen) Klartext-Strings, die der Katalog als scanbaren Untertitel über der Routing-`description` rendert. Auflösung und Fallback regelt `skill-agent-catalog` §Per-Sprache-Kurzbeschreibung
- **KANN [MAY]** beliebige der optionalen Use-Case-Felder `use_when`, `dont_use_when`, `see_also` oder `examples` enthalten; das detaillierte Schema und die Validierung leben in `skill-agent-catalog` §Use-Case-Metadaten. Autoren **SOLLTEN [SHOULD]** sie deklarieren, sobald Überlappung mit anderen Artefakten wahrscheinlich ist, damit der Katalog scanbar bleibt und der Cross-Linking-Pass verwandte Artefakte verbinden kann

### Frontmatter-Validierung (Agent-Skills-Spezifikation und Anthropic-Platform-Limits)

Folgt der formalen Agent-Skills-Spezifikation ([R1](#referenzen)) und den von Anthropic veröffentlichten Validierungsregeln ([R2](#referenzen)); den Source-Slug zitieren, wenn ein Finding eine konkrete Grenze pinnt.

- **MUSS [MUST]** `name` zwischen 1 und 64 Zeichen halten, nur ASCII-Kleinbuchstaben, Ziffern und Bindestriche enthalten, **DARF NICHT [MUST NOT]** mit einem Bindestrich beginnen oder enden und **DARF NICHT [MUST NOT]** aufeinanderfolgende Bindestriche (`--`) enthalten
- **DARF NICHT [MUST NOT]** die reservierten Wörter `anthropic` oder `claude` als Wert von `name` oder an irgendeiner Stelle innerhalb von `name` verwenden, gemäß Upstream-Plattform-Validator. Die Reserved-Word-Regel **gilt ausschließlich für `name`**: Beschreibende Felder wie `description` dürfen `claude` legitim erwähnen (z. B. „Claude Code skill for X"), und viele bestehende Skills tun das — eine Einschränkung von `description` würde unnatürliche Umschreibungen erzwingen („der Assistent" / „die Agent-Laufzeit") ohne Mehrgewinn beim Plattform-Validator
  - **Enge Ausnahme** für Artefakte, deren primäre Verantwortung das Authoring oder die Pflege einer Claude-Code- oder Anthropic-Plattform-Surface ist (zum Beispiel ein `claude-plugin-developer`-Agent, der Claude-Code-Plugins scaffolden soll): Das Reserved-Token-Verbot **KANN [MAY]** ausgesetzt werden, wenn der Artefakt-Body einen `## Reserved-token rationale`-Abschnitt mitführt, der die Plattform-Surface benennt und auf diese Ausnahme verweist. Der lokale Validator (`scripts/validate_skills.py`) honoriert die Ausnahme, indem er das `frontmatter-name-reserved`-Critical unterdrückt, wenn dieser Body-Abschnitt vorhanden ist; der Upstream-Anthropic-Plattform-Validator honoriert sie nicht, sodass Konsumenten, die das Artefakt durch den Upstream-Intake-Pfad routen, **MÜSSEN [MUST]** umbenennen. Diese Ausnahme tauscht die Plattform-Validator-Spiegel-Parität gegen den Discoverability-Anker, den das reservierte Token bietet; führe keine neuen Artefakte unter dieser Ausnahme ein, sofern die Verantwortung nicht echt die Claude-/Anthropic-Surface selbst betrifft
- **DARF NICHT [MUST NOT]** XML-Tags innerhalb der `name`- oder `description`-Werte enthalten
- **MUSS [MUST]** `description` nicht-leer halten und **DARF NICHT [MUST NOT]** 1024 Zeichen überschreiten
- **MUSS [MUST]** `description` in der **dritten Person** verfassen („Generates …", „Reviews …"), niemals in erster oder zweiter Person („I help …", „You can use this to …"), weil die Description in den System-Prompt von Claude injiziert wird und uneinheitliche Sprachperson die Skill-Discovery verschlechtert ([R2](#referenzen))
- **MUSS [MUST]** in `description` sowohl *was der Skill tut* als auch *wann er einzusetzen ist* benennen — beide Hälften des Discovery-Vertrags; reine Capability-Aussagen ohne Trigger-Phrasen scheitern an der Discovery-Hälfte
- **SOLLTE [SHOULD]**, falls zusätzlich Claude Codes optionales `when_to_use`-Feld ([R3](#referenzen)) verwendet wird, den kombinierten Text aus `description` + `when_to_use` unter 1.536 Zeichen halten; die Laufzeit kürzt alles darüber, und die Kürzung trifft typischerweise die Trigger-Phrasen
- **Namensform**: Die vollständige Namenskonvention — Upstream-Gerundium-Basis, die `<object-noun>-<action>`-Wahl dieses Plugins, die geschlossene Ausnahmeliste (`spec`, `yaml-json-schema`, `quality-gate`), die Eine-Form-pro-Plugin-Regel und die Rename-Policy — gehört `spec/claude/skill-agent-naming/`. Diese Spec wiederholt bewusst nichts davon; bei Diskrepanz gewinnt die Naming-Spec, und `check_name_form` im Validator spiegelt deren geschlossene Listen.
- **DARF NICHT [MUST NOT]** vage oder generische Namen wie `helper`, `utils`, `tools`, `documents`, `data` oder `files` verwenden; sie vereiteln die Discovery, weil Claude allein am Namen nicht erkennen kann, was der Skill tut ([R2](#referenzen))

### Tag-Vokabular
- **SOLLTE [SHOULD]** einen Begriff aus dem Start-Vokabular unten bevorzugen, wenn einer passt, damit Artefakte im selben funktionalen Cluster denselben Tag-String teilen
- **KANN [MAY]** einen neuen Tag einführen, der der obigen Normalisierungsregel folgt, wenn kein Start-Begriff passt; Wildwuchs vermeiden, indem ein bestehender Tag wiederverwendet wird, wann immer er vertretbar passt

Start-Vokabular:
- `pull-request`: PR-Authoring, -Labeling, -Landing
- `review`: Review auf Spec-, Skill-, Agent- oder PR-Ebene
- `audit`: Drift-, Compliance-, Vokabular-, Dependency-Audits
- `scaffolding`: Projektstruktur, Katalog-Verdrahtung, Skill-/Agent-Scaffolding
- `prose`: Vale-Style-Kuratierung, Schreibleitlinien, Dokumentationsprosa
- `audience`: Zielgruppen-Identifikation und nachgelagerte Doku-Gestaltung
- `release`: Release-Automation, Changelogs, Versionierung
- `quality-gate`: Lint, Typecheck, Test
- `dependency`: CVE-Scans, Lizenz-Compliance, Lockfile-Hygiene
- `design`: Marken-/Design-Assets, Bild-Prompts, visuelles Tooling
- `media`: Bild- und Medienverarbeitung oder -generierung
- `privacy`: DSGVO-/Datenschutz-Oberflächen
- `orchestrate`: Multi-Skill-/Multi-Agent-Orchestrierungsabläufe
- `implementation`: praktische Code-Implementierung
- `planning`: Arbeitspaket- und Implementierungsplanung
- `frontend`: im Browser gerenderte UI-Oberflächen
- `ui`: UI/UX-Review und -Optimierung
- `fullstack`: kombinierte Frontend- und Backend-Implementierung
- `issue`: GitHub-Issue-Intake und -Orchestrierung
- `lifecycle`: Sprint-/Feature-Lifecycle-Übergänge und -Trigger
- `triage`: Intake, Klassifikation und Routing von Findings oder Issues
- `validation`: Schema- und Strukturvalidierungs-Tooling
- `requirements`: Requirements-Elicitation und nachgelagerter Planungs-Input

### Quellort (`claude-shared`-Repository)
- **MUSS [MUST]** im Quellbaum von `claude-shared` im `skills/`-Ordner des besitzenden Plugins liegen: `skills/<name>/` für `nolte-shared` (das Plugin im Repository-Wurzelverzeichnis), `plugins/<plugin>/skills/<name>/` für jedes andere Plugin; welches Plugin einen Skill besitzt, regelt `plugin-scoping`
- **MUSS [MUST]** als Bestandteil genau eines Claude-Code-Plugins dieses Repositorys ausgeliefert werden, nämlich desjenigen, dessen `.claude-plugin/plugin.json` an der Plugin-Wurzel dieses Ordners liegt und das die `.claude-plugin/marketplace.json` des Repositorys listet; kein Skill in diesem Repository existiert außerhalb eines Plugin-Scopes

### Verteilung
- **MUSS [MUST]** konsumierende Projekte ausschließlich über den Claude-Code-Plugin-Mechanismus erreichen — das besitzende Plugin wird über seinen Marketplace-Eintrag installiert, und Claude Code findet den Skill aus dem `skills/<name>/`-Pfad dieses Plugins heraus
- **DARF NICHT [MUST NOT]** durch Kopieren in das `.claude/skills/<name>/`-Verzeichnis eines konsumierenden Projekts, durch Symlink, durch Vendoring oder auf irgendeinem anderen Out-of-Band-Pfad verteilt werden; solche Kopien driften gegenüber der Quelle und untergraben den Sinn eines geteilten Plugins
- **DARF NICHT [MUST NOT]** eine Plugin-Version in irgendeiner `.claude-plugin/plugin.json` oder im Marketplace-Katalog manuell als Teil eines PRs erhöhen, der einen Skill hinzufügt, umbenennt, entfernt oder wesentlich ändert; die Version wird vom veröffentlichten GitHub-Release-Tag abgeleitet und ausschließlich durch den Release-Workflow auf dem Default-Branch aktualisiert — siehe `release-automation` §Abgleich versionstragender Dateien für den Mechanismus (einschließlich des Fallback Paths, bei dem ein Maintainer einen dedizierten `chore(release): <tag>`-PR eröffnet)
- **KANN [MAY]** in einem konsumierenden Projekt neben projektlokalen Skills unter dessen eigenem `.claude/skills/` koexistieren; solche projektlokalen Skills liegen außerhalb des Scopes dieser Spec und **DÜRFEN NICHT [MUST NOT]** einen Namen wiederverwenden, der bereits in einem der Plugins dieses Repositorys belegt ist
- **DARF NICHT [MUST NOT]** ein Per-Skill-Feld für `version` oder Kompatibilitäts-Metadaten mitführen; Versionierung ist plugin-scoped (eine Manifest-Version, die alle Plugins dieses Repositorys im Lockstep teilen, abgeleitet vom Release-Tag gemäß `release-automation` §Abgleich versionstragender Dateien), die Per-Skill-Änderungsgeschichte ist die Git-History, und Kompatibilität ist eine Plugin-Level-Angelegenheit

### Laufzeit-Auffindbarkeit (konsumierendes Projekt)
- **MUSS [MUST]** von Claude Code aus dem Plugin-Skills-Pfad geladen werden, sobald das Plugin installiert ist; der Skill erscheint dem Nutzer als `<plugin>:<name>` (zum Beispiel `nolte-shared:spec`). Der nutzerseitige Slash-Command wird direkt aus `name` abgeleitet (`/<plugin>:<name>`); es gibt keinen separaten Command-Identifier, sodass Ordnername, Frontmatter-`name` und Slash-Command zwangsläufig identisch sind
- **DARF NICHT [MUST NOT]** irgendeinen spezifischen absoluten oder projekt-relativen Laufzeit-Pfad voraussetzen; alle internen Pfade bleiben relativ zum Skill-Ordner und funktionieren überall dort, wo Claude Code das Plugin entpackt oder einbindet

### Empfehlungen
- **SOLLTE [SHOULD]** einen Abschnitt „Hard rules" enthalten, der Invarianten auflistet, die niemals gebrochen werden dürfen
- **SOLLTE [SHOULD]** `SKILL.md` als weiches Ziel etwa unter 150 Zeilen halten; längere Inhalte in referenzierte Dateien auslagern
- **SOLLTE [SHOULD]** unterstützende Dateien in konventionelle Unterordner legen: `templates/` (oder `assets/`), `references/`, `examples/`, `scripts/`
- **KANN [MAY]** Beispiel-Nutzer-Prompts und erwartetes Verhalten in `examples/` enthalten
- **KANN [MAY]** ein kleines Konfigurationsschema enthalten, falls der Skill projektbezogene Konfiguration benötigt

### Autoren-Qualität (gemäß Anthropic-Skill-Creation-Best-Practices)

Folgt der öffentlichen Leitlinie unter <https://agentskills.io/skill-creation/best-practices> ([R4](#referenzen)) und der offiziellen Anthropic-Skill-Authoring-Seite ([R2](#referenzen)); den Source-Slug zitieren, wenn ein Finding eine konkrete Regel pinnt.

- **MUSS [MUST]** `SKILL.md` unter 500 Zeilen und 5.000 Tokens halten (upstream ist die **5.000-Token-Zahl der eigentliche Hard-Cap**, identisch in der formalen Spezifikation ([R1](#referenzen)) und der Best-Practices-Seite ([R2](#referenzen)), während die **500-Zeilen-Zahl ein weicher Performance-Richtwert** ist — „for optimal performance"; dieses Plugin hält beide als MUSS für ein stabiles, kompaktierungs-überlebendes Authoring-Budget); Inhalte darüber **MÜSSEN [MUST]** in `references/`, `templates/`/`assets/` oder `scripts/` ausgelagert werden und **MÜSSEN [MUST]** eine explizite Lade-Trigger-Formulierung („Read X when Y", „use template Z for output Q") in `SKILL.md` tragen, damit Progressive Disclosure wie vorgesehen funktioniert
- **SOLLTE [SHOULD]** einen **Gotchas**-Abschnitt enthalten, der konkrete Korrekturen zu nicht-offensichtlichen Umgebungs-Fakten auflistet, die der Agent sonst falsch annehmen würde; das ist unterschiedlich vom **Hard rules**-Abschnitt (Invarianten) und von generischen Ratschlägen ([R4](#referenzen))
- **SOLLTE [SHOULD]** die Spezifität der Anweisungen an die Fragilität der Aufgabe anpassen (Freiheit plus *Warum* für flexible Aufgaben; präskriptiv für fragile oder sequenzielle Operationen), **einen klaren Default vorgeben** statt eines Menüs gleichwertiger Optionen und **Prozeduren statt Deklarationen bevorzugen** (vermitteln, wie eine Problemklasse anzugehen ist, nicht was für eine konkrete Instanz produziert werden soll) ([R4](#referenzen))
- **SOLLTE [SHOULD]** den Skill auf realer Expertise verankern — aus einer praktischen Aufgabe extrahieren oder aus projekt-spezifischen Artefakten synthetisieren (Runbooks, Code-Review-Kommentare, Versionsgeschichte, Fehlerfälle) statt allein aus generischer LLM-Ausgabe ([R4](#referenzen))
- **SOLLTE [SHOULD]** den **Default-Test „Claude weiß das schon"** anwenden, bevor irgendein erklärender Absatz hinzugefügt wird — jeden Inhaltsblock prüfen mit „Braucht Claude diese Erklärung wirklich? Rechtfertigt dieser Absatz seine Token-Kosten?" und Inhalte streichen, die den Test nicht bestehen ([R2](#referenzen))
- **SOLLTE [SHOULD]** **konsistente Terminologie** im gesamten Skill verwenden: für jedes Konzept einen Begriff wählen („API endpoint" vs. „URL" vs. „API route") und durchziehen; gemischte Terminologie verschlechtert die Befolgung der Anweisungen messbar ([R2](#referenzen))
- **DARF NICHT [MUST NOT]** zeitabhängige Informationen enthalten, die später falsch werden (z. B. „vor August 2025 die alte API verwenden"); historischer Kontext gehört in einen expliziten `## Old patterns`-Abschnitt mit Collapsible, niemals inline ([R2](#referenzen))
- **MUSS [MUST]** Forward-Slash-Pfade (`scripts/helper.py`, `references/guide.md`) in jeder Referenz im Skill verwenden, niemals Windows-Backslashes — Unix-Pfade funktionieren überall, Windows-Pfade brechen unter Unix ([R2](#referenzen))
- **MUSS [MUST]** beim Verweis auf MCP-Tools aus Skill-Prosa heraus die voll qualifizierte `ServerName:tool_name`-Syntax verwenden (`BigQuery:bigquery_schema`, nicht `bigquery_schema`); ohne Server-Präfix scheitert die Laufzeit beim Auflösen, sobald mehrere MCP-Server vorhanden sind ([R2](#referenzen))
- **KANN [MAY]** wiederverwendbare Skripte in `scripts/` bündeln, wenn Iteration zeigt, dass der Agent dieselbe Logik in jedem Lauf neu erfindet, und **KANN [MAY]** einen **Validation-Loop**- oder **Plan-Validate-Execute**-Unterabschnitt ergänzen, wenn der Skill Batch- oder destruktive Operationen ausführt ([R2](#referenzen), [R4](#referenzen))
- **SOLLTE [SHOULD]** beim Bündeln von Skripten **„solve, don't punt"** anwenden — das Skript behandelt eigene Fehlerfälle (Datei fehlt → mit Default anlegen; Permission denied → graceful Fallback) statt zu scheitern und die Wiederherstellung Claude zu überlassen ([R2](#referenzen))
- **SOLLTE [SHOULD]** jede vom Skript deklarierte Konfigurationskonstante begründen; „Voodoo-Konstanten" (`TIMEOUT = 47`, `RETRIES = 5`) ohne erklärenden Inline-Kommentar sind ein `Warning`-würdiger Authoring-Smell ([R2](#referenzen))
- **MUSS [MUST]** in jeder Prosa, die ein Skript erwähnt, die **Ausführungs-Absicht explizit machen**: entweder „Run `analyze_form.py` to extract fields" (ausführen) oder „See `analyze_form.py` for the field extraction algorithm" (als Referenz lesen); Mehrdeutigkeit hier führt dazu, dass Claude die falsche Wahl trifft und Tokens verschwendet ([R2](#referenzen))

### Operations-Vokabular

Ein Skill, der mehr als eine **dispatchbare Operation** anbietet (einen vom Aufrufer wählbaren Modus wie `audit` vs. `migrate` vs. `patch`), dokumentiert sie in einem `## Operations`-Block. Dieser Abschnitt legt Benennung und Überschriften-Form dieses Blocks fest, damit Skill-Autoren, Reviewer und die Sweep-Tooling eine einheitliche Terminologie teilen. Er bindet die *dispatchbaren Operationen* eines Skills, nicht die sequentiellen Verfahrensschritte einer einzelnen Operation.

- **MUSS [MUST]** `## Operations` (Plural) als Überschrift des Operations-Blocks verwenden; das Singular `## Operation` ist nicht konform
- **SOLLTE [SHOULD]** die Standard-Sektionen in der etablierten Pluralform überschreiben, wo die Sektion eine Liste trägt: `## Preconditions`, `## Inputs`, `## Operations`, `## Examples`, `## Gotchas`, `## Hard rules`. Nur `## Operations` trägt den MUST oben; der Rest ist ein SHOULD, sodass eine bestehende Singular-Überschrift ein Aufräumpunkt statt eines Defekts ist.
- **SOLLTE [SHOULD]** eine Operation, die eine Standard-Scaffolding-Lifecycle-Aktion ausführt, mit dem passenden Verb aus dem Lifecycle-Vokabular benennen, damit Artefakte desselben Clusters gleich lesen: `audit` (lesender Check), `scaffold` (Greenfield-Anlage), `patch` (additive Korrektur), `apply` (audit + scaffold + patch in einem Ablauf), `migrate` (Brownfield → konform), `run` (Standard-Verb für einen Skill mit einer einzigen Operation), `update` (bestehendes Artefakt verändern), `close` (Lifecycle beenden)
- **KANN [MAY]** eine Operation mit einem domänenspezifischen Verb benennen, wenn sie kein sauberes Lifecycle-Äquivalent hat oder das Domänen-Verb wesentlich klarer ist (z. B. das `add` / `promote` / `retarget` eines Planungs-Skills, das `transition` / `decline` eines Sprint-Skills, das `revise` / `propose` eines Content-Skills); die Lifecycle-Liste ist der empfohlene Standard, kein geschlossenes Set, das jedes andere Verb verbietet. Bevorzuge dennoch ein Lifecycle-Verb, wenn eines sauber passt (`audit` statt `validate` oder `scan`, `update` statt `revisit`, `migrate` statt `refactor`), damit die Oberfläche vorhersehbar bleibt
- **Verfahrensschritte sind vom Vokabular ausgenommen.** Ein Skill mit einer einzigen dispatchbaren Operation, der sie als geordneten Ablauf dokumentiert (z. B. `### 1. Detect project kind`, `### 2. Run auditors`, `### 3. Render the report`), bezieht seine Schritt-Überschriften aus der Aufgabe, nicht aus einer Verb-Liste; das sind Schritte einer Operation, keine dispatchbaren Operationen. Für sie gilt nur die Überschriften-Form-Regel unten
- **MUSS [MUST]** Teil-Operationen und Verfahrensschritte als `### N. <verb-or-step>` (nummeriert) oder als H3-Überschrift gefolgt von einem Backtick-zitierten Befehls-Verb betiteln; Buchstaben (`A.`/`B.`/`C.`) und `### Step N` sind nicht konform
- **SOLLTE [SHOULD]** Operations-Namen kurz halten (ein Wort) und innerhalb eines Skill-Clusters konsistent wählen (z. B. sollen Lifecycle-Skills ihre Verben aufeinander abstimmen)

### Progressive Disclosure und Datei-Referenzen

Skills werden von Claude in drei Stufen geladen — Metadaten beim Start (~100 Tokens pro Skill), voller `SKILL.md`-Body bei Trigger, unterstützende Dateien nur bei explizitem Lesen ([R5](#referenzen), [R1](#referenzen)). Die On-Disk-Form **MUSS [MUST]** dieses Lade-Modell unterstützen. Da nur die ~100-Token-Metadaten vorab geladen werden, kann ein Plugin viele Skills ohne Per-Skill-Kontext-Strafe über diese Metadaten hinaus ausliefern ([R5](#referenzen)); die thematische Breite eines Plugins ist daher keine Kontext-Kosten, weshalb der Plugin-Scope nach Distribution statt nach Anzahl geregelt wird (siehe `plugin-scoping`). Vorbehalt: ein offener Claude-Code-Bug (`anthropics/claude-code#14882`, eingereicht 2025-12-20, unbestätigt) berichtet, dass vollständige `SKILL.md`-Bodies beim Start vorgeladen werden, was dem dokumentierten reinen Metadaten-Design widerspricht; bis zur Behebung ist aggressives Skill-Anzahl-Wachstum mit einer gewissen Vorsicht zu behandeln.

- **MUSS [MUST]** Datei-Referenzen innerhalb von `SKILL.md` **maximal eine Ebene tief** halten: `SKILL.md` → `references/foo.md` ist ok; `SKILL.md` → `references/foo.md` → `references/bar.md` ist verboten, weil Claude bei verschachtelten Referenzen partielle Reads (`head -100`) nutzt und dadurch Inhalte verpasst ([R2](#referenzen)). Physische Unterordner-Verschachtelung unter `references/` usw. ist selbst nicht gedeckelt, aber weil jedes Asset direkt aus `SKILL.md` lade-getriggert werden **MUSS [MUST]** und Referenzketten maximal einen Hop tief bleiben **MÜSSEN [MUST]**, sind tief verschachtelte Hilfsbäume praktisch unerreichbar und **SOLLTEN [SHOULD]** vermieden werden
- **MUSS [MUST]** ein **Inhaltsverzeichnis** an den Anfang jeder Datei unter dem `references/`- oder `templates/`-Verzeichnis eines Skills setzen, die länger als 100 Zeilen ist, damit Partial-Read-Vorschauen den vollen Umfang der Datei sichtbar machen; eine `examples/`-Datei wird vollständig geladen, sobald ihr Trigger greift, und braucht keines ([R2](#referenzen))
- **MUSS [MUST]**, jedes Mal wenn `SKILL.md` eine Hilfsdatei referenziert, **was die Datei enthält** und **wann sie zu laden ist** benennen (z. B. „Read `references/api-errors.md` if the API returns a non-200 status code"); ein generisches „see `references/` for details" konterkariert Progressive Disclosure, weil Claude kein Signal für *wann* Laden hat ([R2](#referenzen), [R4](#referenzen))
- **MUSS [MUST]** eine explizite Lade-Trigger-Formulierung in `SKILL.md` für jedes Asset unter `references/`, `templates/`, `assets/`, `scripts/` oder `examples/` tragen. Muster: `„Read <relativer-Pfad> when <Trigger-Bedingung>"` oder `„See <relativer-Pfad> for <spezifisches-Anliegen>"` (mit expliziter „when"- oder „for"-Klausel). Implizite Referenzen ohne Lade-Trigger sind nicht konform, da Claude das Asset unter Progressive Disclosure nicht einblendet.
- **MUSS [MUST]**, wann immer sich eine Regel in `SKILL.md` ändert, die Änderung im selben Arbeitsgang in jede Hilfsdatei tragen, die diese Regel wiederholt — ein `references/`-Digest, eine Checkliste, ein Template, ein Beispiel. Zwei dokumentierte Mechaniken machen eine veraltete Hilfsdatei aktiv irreführend statt bloß redundant: Eine Referenzdatei wird über ihren eigenen Trigger geladen und ist dann der Text vor dem Lauf, während der widersprechende Body bis dahin kompaktiert oder verkürzt neu angehängt worden sein kann (siehe den Authoring-Token-Cap oben, die Gefahr partieller Reads, der die Inhaltsverzeichnis-Regel begegnet, und das Kompaktierungsverhalten, das unten unter §Laufzeit- und Lifecycle-Bewusstsein dokumentiert ist). Dasselbe gilt für im Body genannte Anzahlen über die Hilfsdateien („destilliert aus den sieben zugrunde liegenden Specs") und für jede Regel, die die maßgebliche Spec stromaufwärts geändert hat
- **SOLLTE [SHOULD]** Hilfsdateien nach **Domäne** organisieren, wenn der Skill mehrere Bereiche überspannt (`reference/finance.md`, `reference/sales.md`, `reference/product.md`), damit jede Nutzer-Anfrage nur den relevanten Ausschnitt lädt ([R2](#referenzen))
- **SOLLTE [SHOULD]** den Skill-Scope auf eine **kohärente Arbeits-Einheit** (Funktions-Kohärenz) begrenzen: ein Skill, der „die Datenbank abfragt und Ergebnisse formatiert", ist eine Einheit; ein Skill, der „die Datenbank abfragt, formatiert und administriert", sind zwei Einheiten und sollten getrennt werden ([R4](#referenzen))
- **SOLLTE [SHOULD]** mehrere kleine Single-Capability-Skills, die sich zu größeren Workflows kombinieren, gegenüber einem großen Mehrzweck-Skill bevorzugen; Skills sind als modulare Bausteine konzipiert, und Progressive Disclosure beseitigt die Kontext-Kosten, die viele kleine Skills sonst teuer machen würden ([R5](#referenzen))

### Einen Skill im Fließtext nennen

Ein Text, der einen Skill in einer Skill-Form nennt, liest sich als Delegation, und `tests/test_delegation_targets.py` (#782, #799) prüft, dass jede solche Referenz auf einen Skill auflöst, den dieses Repository ausliefert oder das Harness bereitstellt (`tests/data/harness-builtin-skills.txt`). Die Skill-Formen sind „`<name>` skill" nach einem beliebigen Wort, „Skill `<name>`", „`<name>`-Skill", `Skill("<name>")`, `Skill(skill="<name>")` und der Genitiv Singular „`<name>`-Skills" nach einem der Artikel `des`, `eines`, `keines`, `dieses`, `jenes`, `seines`, `ihres` oder `unseres` direkt davor. Ein Genitiv mit einem Attribut zwischen Artikel und Name ist keine Skill-Form, weil ein Attribut nur mit Grammatik von einer partitiven oder präpositionalen Wendung zu unterscheiden wäre; so wird ein Skill deshalb nur genannt, wenn er ausgeliefert wird. Jede Form erlaubt einen führenden `/` und greift auch, wenn die Referenz innerhalb eines Absatzes über Zeilenumbrüche läuft; eine Leerzeile oder eine Zeile nur aus Blockquote-Markern (`>`) beendet den Text, über den eine Referenz laufen kann, und Code in Fences wird wie Fließtext geprüft. Ein Plural („`<name>` skills" oder „`<name>`-Skills" ohne einen dieser Artikel) und ein Kompositum („`<name>` skill-layer") nennen eine Familie oder eine Spec und sind keine Skill-Formen. Die folgende Konvention stützt sich auf eine feste Form plus eine geprüfte Allowlist und nie auf das Erkennen von Verneinung oder Zeitform im Fließtext, weil ein Guard nicht verlässlich lesen kann, dass ein Skill „nicht mehr existiert" oder „später kommen kann".

- **MUSS [MUST]** einen Skill, den ein Plugin außerhalb dieses Repositorys ausliefert, mit seinem Plugin-Qualifier `<plugin>:<name>` nennen; eine Referenz, deren Präfix eines der Plugins dieses Repositorys nennt, **MUSS [MUST]** einen Skill nennen, den dieses Plugin ausliefert
- **DARF NICHT [MUST NOT]** einen geplanten, bewusst fehlenden oder entfernten Skill oder einen Third-Party-Skill, den kein Plugin ausliefert, in einer Skill-Form nennen, außer die Referenz hat einen Eintrag in der Allowlist des Guards `tests/data/unshipped-skill-references.txt`. Ein Eintrag ist nach Datei und Name geschlüsselt, nennt die exakte Anzahl der Referenzen, trägt eine Art aus dem festen Vokabular `planned | absent | third-party` und eine Begründung. Ein Eintrag, der nichts mehr trifft, lässt den Guard fehlschlagen, ebenso ein `planned`-Eintrag, dessen Skill inzwischen ausgeliefert wird (`spec/project/defect-class-guards/` G4)
- **DARF NICHT [MUST NOT]** einen Plugin-Namen oder einen Agent-Namen in einer Skill-Form schreiben: „ein Skill aus `nolte-engineering`" und „der Agent `lektorat-scanner`"

### Laufzeit- und Lifecycle-Bewusstsein (Claude Code)

Die in diesem Plugin ausgelieferten Skills laufen in Claude Code; das Verständnis des Laufzeit-Vertrags vermeidet Authoring-Fehler, die erst zur Session-Zeit auftreten.

- **MUSS [MUST]** den Body so schreiben, dass sein Inhalt als **Standing Instructions für die restliche Session** trägt, nicht als Einmal-Schritte: Nach Skill-Aufruf wird der gerenderte `SKILL.md`-Inhalt als einzelne Nachricht in die Konversation eingefügt und bleibt dort für den Rest der Session — Claude Code liest die Datei in späteren Turns **niemals** erneut ([R3](#referenzen))
- **MUSS [MUST]** Auto-Compaction überstehen: Nach Komprimierung der Konversation hängt Claude Code die jüngste Invocation jedes Skills wieder an, behält dabei nur die **ersten 5.000 Tokens** pro Skill, mit einem kombinierten Re-Attach-Budget von **25.000 Tokens** über alle invokierten Skills; SKILL.md-Inhalt jenseits der 5.000-Tokens-Marke wird stillschweigend verworfen ([R3](#referenzen)). Der 5.000-Tokens-Authoring-Cap und das 5.000-Tokens-Re-Attach-Fenster sind nicht zufällig identisch — der Skill ist nur dann komplett compaction-safe, wenn er unter dem Limit bleibt
- **KANN [MAY]** beliebige der optionalen Claude-Code-spezifischen Frontmatter-Felder ([R3](#referenzen)) deklarieren, wenn sie zutreffen: `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `model`, `effort`, `context: fork`, `agent`, `hooks`, `paths`, `shell`. Diese erweitern die formale Agent-Skills-Spezifikation ([R1](#referenzen)), sind aber nicht auf Nicht-Claude-Code-Laufzeiten portabel
- **MUSS [MUST]** `allowed-tools` als **Permission-Grant** behandeln (vorab genehmigte Tool-Calls, solange der Skill aktiv ist), nicht als Tool-Restriction; es schränkt nicht ein, was der Skill aufrufen darf, sondern erweitert, was ohne User-Prompt durchläuft. Project-Level-Skills mit `allowed-tools` greifen erst, nachdem der Nutzer den Workspace-Trust-Dialog akzeptiert hat ([R3](#referenzen))
- **MUSS [MUST]**, beim Setzen von `disable-model-invocation: true` für einen Skill, der nur auf explizite User-Anfrage laufen soll, akzeptieren, dass dieser Skill nicht **per `skills:`-Feld in einen Subagent vorab geladen** werden kann — Claude Code überspringt deaktivierte Skills dort und protokolliert eine Warnung ([R3](#referenzen))
- **KANN [MAY]** eine `model`-Override am Skill deklarieren (`model: opus`, `model: haiku`, `model: inherit`); die Override gilt für den Rest des aktuellen Turns und wird **nicht in den Settings persistiert** — beim nächsten Prompt setzt das Session-Modell wieder ein ([R3](#referenzen))
- **KANN [MAY]** `context: fork` zusammen mit `agent: <type>` nutzen, um den Skill in einem geforkten Subagent-Kontext laufen zu lassen (Skill-Inhalt wird zum Prompt, der genannte Agent-Typ liefert Tools und Modell). Dies ist die **Inverse** zum `skills:`-Preload-Feld eines Subagents; beide ergeben dieselbe Komposition über unterschiedliche Eigentümerschaft ([R3](#referenzen)). Wann diese Variante einer `agents/<name>.md`-Datei vorzuziehen ist, regelt `skill-vs-agent`
- **MUSS [MUST]** `paths:` als **Auto-Invocation-Gate verstehen, nicht als Kontext-Budget-Hebel**: Wenn gesetzt, invoziert Claude den Skill automatisch nur, solange die Session mit Dateien arbeitet, die auf die Globs matchen; ein expliziter `/<plugin>:<name>`-Aufruf funktioniert immer, unabhängig davon ([R3](#referenzen)). Es passt daher zu einem Skill, dessen automatische Aktivierung an einen Datei-Kontext gebunden sein soll; es passt **nicht** zu einem Skill, den Operatoren *cold* per natürlicher Sprache aufrufen (die meisten `…-apply`- und Audit-Operatoren hier werden cold aufgerufen), weil das Modell den Skill außerhalb eines Pfad-Matches nicht mehr von selbst erreicht. `paths:` ist **kein** verlässlicher Weg, die dauerhaft geladene Routing-Fläche zu verkleinern — die `description` des Skills treibt weiterhin die Auffindbarkeit —, daher für Routing-Budget-Entlastung `disable-model-invocation: true` plus eine knappere `description` nutzen, nicht `paths:`. Die beiden Felder sind orthogonal: `disable-model-invocation` blockiert die Modell-Invocation vollständig, die Kombination mit `paths:` ist daher redundant
- **DARF NICHT [MUST NOT]** `disable-model-invocation: true` auf einem Skill setzen, den ein anderer Skill **mid-flow als Teil seiner Orchestrierung dispatcht**. Das Flag sperrt die modellgetriebene Invocation, sodass der orchestrierende Skill ihn nicht mehr erreicht und die Kette still ins Leere läuft — etwa `sprint-review`s Opt-in-Dispatch in `release-publish-trigger` oder jeder Skill, den ein anderer Skill in einem „dann dispatch X"-Schritt benennt. Das Flag bleibt **terminalen, user-invozierten** Seiteneffekt-Skills (`/deploy`-artig) vorbehalten, die kein anderer Skill aufruft; vor dem Setzen gegen die Skill-Fläche prüfen (Skill-Namen über benachbarte `SKILL.md`-Bodies grep'en) ([R3](#referenzen))

### Evaluations-Disziplin

- **SOLLTE [SHOULD]** **Evaluations vor ausführlicher Dokumentation aufbauen**: Lücken identifizieren, indem Claude auf repräsentativen Aufgaben ohne den Skill läuft, die spezifischen Fehler dokumentieren und dann nur die Anweisungen schreiben, die diese Lücken schließen ([R2](#referenzen))
- **SOLLTE [SHOULD]** mindestens **drei Evaluations-Szenarien** pro nicht-trivialem Skill ausliefern (Eingabe-Prompt, optionale Eingabe-Dateien, erwartetes Verhalten) unter `examples/` oder einem benachbarten Ort, damit Iteration auf beobachtbarem Verhalten statt auf Authoring-Intuition basiert ([R2](#referenzen))
- **SOLLTE [SHOULD]** den Skill **gegen jedes Modell testen, mit dem er eingesetzt werden soll** — Haiku, Sonnet und Opus; was für Opus funktioniert, gibt Haiku evtl. nicht genug Anleitung; was für Haiku klar ist, kann für Opus überflüssig erklären ([R2](#referenzen))
- **KANN [MAY]** die Skill-Struktur mit dem Upstream-`skills-ref`-Validator validieren (`skills-ref validate ./skills/<name>`), bevor ein PR aufgemacht wird; der Validator fängt Frontmatter- und Naming-Probleme, die diese Spezifikation nicht erschöpfend auflistet ([R1](#referenzen))

### Wiederaufnehmbare Runs
- **MUSS [MUST]** `resumable: true` im `SKILL.md`-Frontmatter deklarieren, wenn der normale Kontrollfluss des Skills mehr als ein Genehmigungsgate oder mehr als eine benannte interne Phase umfasst, und `spec/claude/resumable-work/` für den On-Disk-Envelope, die Checkpoint-Kadenz, das Re-Invocation-Prompt und den Lebenszyklus befolgen; die tragenden Regeln leben in jener Spec und werden hier nicht dupliziert
- **MUSS [MUST]** Resume-Support im `description`-Text des Skills erwähnen, wann immer `resumable: true` gesetzt ist, damit Operator:innen, die den Katalog lesen, wissen, welche Workflows sich gefahrlos unterbrechen lassen
- **SOLLTE NICHT [SHOULD NOT]** `resumable: true` für Einmal-Skills deklarieren, deren komplette Ausführung ein einzelner Bash-Aufruf oder ein einzelner Tool-Call ist, der billig neu startbar ist

## Akzeptanzkriterien
- [ ] Quellordner existiert unter `skills/<name>/` (`nolte-shared`) oder `plugins/<plugin>/skills/<name>/` (jedes andere Plugin) in `claude-shared` mit `<name>` in ASCII-Kebab-Case
- [ ] Das besitzende Plugin hat eine gültige `.claude-plugin/plugin.json`, und die `.claude-plugin/marketplace.json` des Repositorys listet dieses Plugin und stellt den Skill damit als dessen Teil bereit
- [ ] Skill ist in einem konsumierenden Projekt allein durch Installation des besitzenden Plugins aus dem Marketplace auffindbar — kein manuelles Kopieren oder Symlinken nach `.claude/skills/` ist nötig oder zulässig
- [ ] Die Plugin-Version in `.claude-plugin/plugin.json` entspricht dem zuletzt veröffentlichten GitHub-Release-Tag (gepflegt gemäß `release-automation` §Abgleich versionstragender Dateien, nicht durch Skill-Änderungs-PRs); kein Diff am `version`-Feld erscheint in einem PR, dessen alleiniger Zweck das Hinzufügen, Umbenennen oder Entfernen eines Skills ist
- [ ] `SKILL.md` parst mit gültigem YAML-Frontmatter, das `name` und `description` enthält
- [ ] `name` im Frontmatter entspricht dem Ordnernamen
- [ ] `description` nennt die konkreten Nutzer-Formulierungen, die den Skill auslösen sollen
- [ ] Falls `tags` im Frontmatter deklariert ist, ist jeder Eintrag ein kleingeschriebener ASCII-Kebab-Case-String ≤30 Zeichen, und die Liste enthält höchstens 5 Einträge
- [ ] Kein `tags`-Eintrag beginnt mit `_` (Unterstrich-Präfix ist für Auto-Tags des Katalog-Generators reserviert)
- [ ] Frontmatter deklariert ein `phase`-Feld, dessen Wert einer von `vision`, `plan`, `design`, `build`, `review`, `quality`, `close-release` oder `cross-cutting` ist
- [ ] Falls `summary` oder ein `summary_<lang>` deklariert ist, ist der Wert ein nicht-leerer Klartext-String mit ≤200 Zeichen
- [ ] Falls `use_when`, `dont_use_when`, `see_also` oder `examples` deklariert ist, entspricht der Wert dem Schema aus `skill-agent-catalog` §Use-Case-Metadaten
- [ ] Falls `paths:` deklariert ist, soll die automatische Aktivierung des Skills datei-kontext-gebunden sein (kein cold per natürlicher Sprache aufgerufener Operator), und `paths:` wird nicht als Routing-Budget-Hebel verwendet
- [ ] Kein Skill setzt `disable-model-invocation: true`, während ein anderer Skill ihn mid-flow dispatcht (geprüft durch Grep des Skill-Namens über benachbarte `SKILL.md`-Bodies)
- [ ] Skill funktioniert in einem nachgelagerten Projekt, das keinen claude-shared-spezifischen Kontext enthält, geladen über das Plugin
- [ ] Keine hartkodierten absoluten Pfade; alle internen Pfade sind relativ zum Skill-Ordner oder zum Projekt, auf dem der Skill operiert
- [ ] Falls der Skill Dateien schreibt, sind Zielorte und Vorbedingungen dokumentiert
- [ ] Das Review eines einzelnen Skills gegen diese Spec folgt `spec/claude/skill-review/`; die Review-Ausgabe entspricht `spec/claude/review-plan/` und liegt unter `.audits/skill-review/<name>.md`
- [ ] Jede `SKILL.md` ist unter 500 Zeilen und 5.000 Tokens, und jedes referenzierte Asset unter `references/` / `templates/` / `assets/` / `scripts/` ist mit einer expliziten Lade-Trigger-Formulierung in `SKILL.md` gepaart
- [ ] `name` ist 1–64 Zeichen, ASCII-Kleinbuchstaben/-Ziffern/-Bindestriche, beginnt und endet nicht mit `-`, enthält kein `--` und enthält keinerlei Vorkommen der reservierten Tokens `anthropic` oder `claude`
- [ ] `description` ist nicht leer, ≤1024 Zeichen, in dritter Person verfasst und benennt sowohl *was* der Skill tut als auch *wann* er einzusetzen ist
- [ ] Kombinierter Text `description` + `when_to_use` ist unter 1.536 Zeichen
- [ ] Keine Datei-Referenz innerhalb von `SKILL.md` zeigt über eine andere Datei weiter (jede Referenz ist maximal einen Hop von `SKILL.md` entfernt)
- [ ] Jede `references/`- oder `templates/`-Datei länger als 100 Zeilen beginnt mit einem Inhaltsverzeichnis
- [ ] Keine Hilfsdatei formuliert eine Regel, die `SKILL.md` inzwischen geändert hat, keine im Body genannte Anzahl über die Hilfsdateien widerspricht dem, was dort liegt, und keine vom Skill aus seiner maßgeblichen Spec wiederholte Regel hängt hinter deren Wortlaut zurück
- [ ] Jede Skript-Referenz macht die Ausführungs-Absicht explizit („Run X to …" vs. „See X for the algorithm of …")
- [ ] Alle Pfade in `SKILL.md` und Hilfsdateien verwenden Forward-Slashes
- [ ] Kein Skill in `skills/` referenziert ein MCP-Tool ohne den `ServerName:tool_name`-Qualifier
- [ ] Jede Referenz in Skill-Form in einem Skill, Agent oder einer Spec löst auf einen Skill auf, den dieses Repository ausliefert oder das Harness bereitstellt, trägt einen `<plugin>:<name>`-Qualifier für ein Plugin außerhalb dieses Repositorys oder hat einen Eintrag in `tests/data/unshipped-skill-references.txt` mit einer Art aus `planned | absent | third-party` und einer Begründung; kein Plugin-Name und kein Agent-Name steht in einer Skill-Form
- [ ] Keine `SKILL.md` deklariert einen `name`, der die reservierten Tokens `anthropic` oder `claude` enthält; andere Frontmatter-Felder (`description`, `tags`, `when_to_use` etc.) DÜRFEN diese Begriffe erwähnen

## Referenzen

- [R1] Agent Skills, formale Spezifikation — <https://agentskills.io/specification>
- [R2] Skill authoring best practices, Anthropic-Plattform-Doku — <https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices>
- [R3] Extend Claude with skills, Claude-Code-Doku — <https://code.claude.com/docs/en/skills>
- [R4] Best practices for skill creators, agentskills.io — <https://agentskills.io/skill-creation/best-practices>
- [R5] Equipping agents for the real world with Agent Skills, Anthropic Engineering, 2025-10-16 — <https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills>
- [R6] anthropics/skills (kanonisches Anthropic-Skill-Repository) — <https://github.com/anthropics/skills>

## Offene Fragen
_Derzeit keine._
