# Repository-Projektstruktur

Status: draft

## Kontext
Projekte in diesem Ökosystem haben eine wiedererkennbare Form auf der Festplatte: eine Python- (oder mehrsprachige) Codebasis mit MkDocs-Dokumentation, Taskfile-basierter Automatisierung, pre-commit- und Renovate-Hygiene, einem `spec/`-Ordner für Anforderungen und Claude-Code-Integration über `CLAUDE.md` und `.claude/`. Referenzimplementierungen sind [`nolte/kamerplanter`](https://github.com/nolte/kamerplanter) (mehrteiliges Repository mit Backend, Frontend, Knowledge Service und HA-Integration) und [`nolte/kamerplanter-ha`](https://github.com/nolte/kamerplanter-ha) (fokussierte Home-Assistant-Custom-Integration). Neue Repositories sollen denselben strukturellen Konventionen folgen, damit Tooling-Erwartungen, CI-Verdrahtung, Onboarding und KI-gestützte Workflows projektübergreifend gleich funktionieren.

## Ziele
- Jedes neue Git-Repository hat ein vorhersagbares Top-Level-Layout, durch das sich Menschen und KI-Agenten ohne projektspezifische Entdeckung orientieren können
- Gemeinsames Tooling (pre-commit, Renovate, MkDocs, Taskfile) ist konsistent und an denselben Stellen eingebunden
- Abhängigkeits-Hygiene ist portfolioweit automatisiert: jedes Repository setzt Renovate gegen das gemeinsame `nolte/gh-plumbing`-Preset ein, sodass Security- und Versions-Updates als PRs ankommen, ohne dass die Renovate-Konfiguration pro Repository abdriftet — Renovate ist damit ein elementarer Bestandteil jedes Projekts und kein optionales Add-on
- Claude-Code-Integration (`CLAUDE.md`, `.claude/`) ist vom ersten Tag an vorhanden
- Die Form skaliert von einem Einzweck-Repository bis zum mehrteiligen Monorepo, ohne reorganisiert werden zu müssen
- Lokale Entwicklerkommandos und CI-Aufrufe laufen über dieselben Einstiegspunkte

## Nicht-Ziele
- Wahl der Programmiersprache (Python, TypeScript, Go etc.)
- Spezifische CI-Plattform-Features oder die Inhalte einzelner Workflow-Jobs
- Fach- oder Geschäftslogik
- Release-, Versionierungs- und Veröffentlichungsprozesse (separate Spec)
- Branching- bzw. Git-Flow-Konventionen (separate Spec)

## Anforderungen

### Top-Level-Dateien
- **MUSS [MUST]** eine `README.md` im Repository-Wurzelverzeichnis enthalten mit Projektvorstellung, Feature-Übersicht, Quickstart und Verweisen auf die vollständige Dokumentation; die innere Struktur dieser Datei (Pflicht-Abschnitte, Reihenfolge, Badges, Cross-Repository-Links) wird von der `readme-structure`-Spec geregelt
- **MUSS [MUST]** eine `.gitignore` enthalten
- **DARF NICHT [MUST NOT]** einen `.gitignore`-Eintrag tragen, der `.audits/issue-orchestrate/` oder `.audits/issue-batch-integration/` ignoriert, die Pfade, in die die Orchestrierungs-Skills ihre lauf-gebundenen Artefakte schreiben (gemäß `spec/project/issue-orchestration/` §Lebenszyklus des Voranalyse-Artefakts (transient) und `spec/project/issue-batch-integration/` §D); ein breiter Eintrag `/.audits/` ignoriert beide. Einträge für datierte, sich ansammelnde Audit-Aufzeichnungen (zum Beispiel `.audits/2026-Q*/`) bleiben erlaubt
- **MUSS [MUST]** eine `CLAUDE.md` enthalten, die KI-gestützte Entwicklungs­konventionen, Architektur-Hinweise und Kommando-Einstiegspunkte des Repositories dokumentiert
- **MUSS [MUST]** eine `renovate.json5` (der kanonische Standard — JSON5 ist bevorzugt, weil die Portfolio-Presets auf Inline-Kommentaren beruhen) oder `renovate.json` (der Fallback, nur zulässig, wo JSON5-Tooling nicht verfügbar ist) enthalten, die das portfolioweite Preset `github>nolte/gh-plumbing//renovate-configs/common#<tag>` erweitert — an einen Release-Tag gepinnt (zum Beispiel `#v1.1.12`) —, damit die Renovate-Konfiguration portfolio­übergreifend konsistent bleibt; per-Repository-Überschreibungen **SOLLTEN [SHOULD]** schmal gehalten werden (typischerweise Package-Gruppierungen oder Automerge-Regeln)
- **MUSS [MUST]** die Renovate GitHub App (<https://github.com/apps/renovate>) auf dem Repository installiert haben, damit die obige `renovate.json5`-Konfiguration tatsächlich Dependency-Updates auslöst; ohne die App ist die Konfigurationsdatei wirkungslos und es entstehen weder PRs noch ein Dependency-Dashboard-Issue — es gilt dasselbe Probot-artige Installationsmuster wie für `settings` / `boring-cyborg`, und die Installation ist menschlich-genehmigt
- **MUSS [MUST]** eine `.pre-commit-config.yaml` enthalten, die für den Stack relevante Linter und Formatter fixiert
- **MUSS [MUST]** eine `LICENSE`-Datei im Wurzelverzeichnis enthalten, wenn das Repository öffentlich oder zur Weiterverbreitung gedacht ist; **SOLLTE [SHOULD]** andernfalls

### Claude-Code-Integration
- **MUSS [MUST]** ein `.claude/`-Verzeichnis mit projektbezogener Claude-Code-Konfiguration enthalten (beliebige Kombination aus `agents/`, `skills/`, `commands/` und `settings*.json` je nach Bedarf)
- **MUSS [MUST]** `CLAUDE.md` und `.claude/` mit dem tatsächlich verwendeten Stand des Repositories synchron halten; veraltete Verweise gelten als Fehler

### CI und Automatisierung
- **MUSS [MUST]** ein `.github/`-Verzeichnis mit Workflows unter `.github/workflows/` enthalten
- **MUSS [MUST]** eine `Taskfile.yml` (oder `Taskfile.yaml`) im Repository-Wurzelverzeichnis enthalten, die reproduzierbare Kommandos mindestens für Test-, Lint- und Docs-Ziele bereitstellt; das kanonische Target-Vokabular der Datei, das Namespacing, die Argument-Durchreichung und die Konventionen für geteilte Taskfiles werden von `spec/project/taskfile/` geregelt; über die geforderte Existenz der Datei hinaus fixiert diese Spec nur die einzelnen Target-Namen, auf die sich ihre eigenen Anforderungen stützen (`task check` und `task setup`, unten), und überlässt das kanonische Vokabular und die Konventionen jener Spec
- **MUSS [MUST]** in einem Repository mit Lint-, Typecheck- oder Testcode das aggregierte Quality-Gate unter dem portfolio-kanonischen Target-Namen `task check` bereitstellen (die Regel gehört `spec/project/quality-gate/`), damit der Aufruf des Gates portfolioübergreifend identisch bleibt; die Zusammensetzung und der Output-Vertrag des Gates werden von `spec/project/quality-gate/` geregelt und diese Spec listet sie nie selbst auf, sondern fixiert nur den kanonischen Target-Namen
- **SOLLTE [SHOULD]** ein `setup`-Target bereitstellen, das die projektlokale Umgebung erzeugt und Hooks/Abhängigkeiten installiert, damit das Onboarding nach dem ersten Klonen ein einziges Kommando ist
- **SOLLTE [SHOULD]** Lint-, Test- und Docs-Kommandos in der CI über Taskfile-Targets aufrufen, damit lokales Verhalten und CI-Verhalten identisch bleiben
- **SOLLTE [SHOULD]** CI-Status-Badges für die primären Workflows in der `README.md` anzeigen

### Release- und Dokumentations-Workflows
Das `nolte/gh-plumbing`-Portfolio liefert wiederverwendbare Workflows für Release-Management und Dokumentations-Auslieferung. `spec/project/branching-model/` §Erforderliche GitHub-Workflows ist die kanonische Quelle der verpflichtenden Liste (aktuell vier Workflows). Diese Spec hebt zusätzlich die Dokumentations- und Packaging-Begleiter hervor, damit ein Projektstruktur-Audit sie auch dann erkennt, wenn die branching-model-Spec isoliert betrachtet wird, listet die verpflichtende Menge selbst aber nicht — Änderungen daran erfolgen in `branching-model`, nie hier.

- **MUSS [MUST]** jeden Release-Management-Workflow enthalten, den `spec/project/branching-model/` §Erforderliche GitHub-Workflows vorschreibt, jeweils verkabelt mit dem entsprechenden wiederverwendbaren Workflow unter `nolte/gh-plumbing/.github/workflows/`. Der aktuelle Satz ist `release-drafter.yml`, `release-publish.yml`, `release-cd-refresh-master.yml` und `automerge.yaml`; die autoritative Aufzählung lebt in `branching-model`
- **SOLLTE [SHOULD]** `.github/workflows/release-cd-deliver-docs.yml` enthalten — getriggert auf `release: [published]` und aufrufend `nolte/gh-plumbing/.github/workflows/reusable-mkdocs.yaml` —, sobald `mkdocs.yml` vorhanden ist, damit die Dokumentation mit jedem Release neu veröffentlicht wird
- **KANN [MAY]** einen repository-spezifischen Packaging-Workflow enthalten (zum Beispiel eine `release.yml`, die `manifest.json` patcht, ein ZIP baut und via `gh release upload` hochlädt), getriggert auf `release: [published]`, wenn das Repository ein Auslieferungs-Artefakt wie eine HACS-Integration verschifft
- **MUSS [MUST]** jede Referenz auf einen wiederverwendbaren Workflow außerhalb des Repositories über einen vollständigen Commit-Digest mit einem nachgestellten Kommentar, der den Release-Tag nennt (zum Beispiel `@<full-length commit digest> # v1.1.12`), an ein Release pinnen statt an einen bloßen Tag oder einen beweglichen Branch, damit das Release-Pipeline-Verhalten reproduzierbar bleibt (die Pin-Form, die `spec/project/workflow-health/` verlangt)

Versionierungs-Policy und die Draft→Published-Release-Mechanik werden von `spec/project/release-automation/` und `spec/project/release-artifact/` geregelt; diese Spec referenziert sie und listet sie nie selbst auf.

### GitHub-Repository-Konfiguration
- **MUSS [MUST]** GitHub-Repository-Einstellungen — Topics, Beschreibung, Homepage, Branch-Protection, Labels, Mitarbeitende und Merge-Button-Optionen — als Code über `.github/settings.yml` verwalten, konsumiert von der [Probot-Settings-App](https://probot.github.io/apps/settings/)
- **MUSS [MUST]** die portfolioweiten Defaults über `_extends: nolte/gh-plumbing:.github/commons-settings.yml` erben (die Kurzform `gh-plumbing:.github/commons-settings.yml` ist innerhalb der `nolte`-Organisation gleichwertig) und die per-Repository-Inhalte auf repository-spezifische Felder wie `name`, `description`, `homepage` und `topics` beschränken
- **DARF NICHT [MUST NOT]** Repository-Einstellungen manuell über die GitHub-UI pflegen, sobald `.github/settings.yml` vorhanden ist; jede UI-Änderung gilt als Drift und muss in die Datei zurückgeführt werden
- **MUSS [MUST]** jede Label-`description` in `.github/settings.yml` (und in jeder geerbten `commons-settings.yml`) auf **maximal 100 Zeichen** begrenzen (gezählt als UTF-16-Code-Units, entsprechend JavaScript `String.length` und der Durchsetzung durch die GitHub-API). Die GitHub-Labels-API lehnt längere descriptions mit HTTP 422 `description is too long (maximum is 100 characters)` ab, woraufhin die Probot-Settings-App genau dieses eine Label still überspringt und der Rest des Sync-Laufs fehlerfrei durchläuft, ohne dass der Fehler an das Repository zurückgemeldet wird. Beobachtet am 2026-05-01 in `nolte/gh-plumbing`: eine 117-Zeichen-Description am `release`-Label hat verhindert, dass es im Live-Repo angelegt wurde, während die übrigen 19 Labels desselben Sync-Laufs erfolgreich landeten
- **MUSS [MUST]** eine `.github/release-drafter.yml` enthalten, die `nolte/gh-plumbing:.github/commons-release-drafter-v8.yml` erweitert, um den Release-Notes-Drafter zu speisen (der zugehörige Workflow wird von der branching-model-Spec beschrieben)
- **SOLLTE [SHOULD]** eine `.github/boring-cyborg.yml` enthalten, die `nolte/gh-plumbing:.github/commons-boring-cyborg.yml` erweitert, für Newcomer-Onboarding, Auto-Labeling und Reviewer-Zuweisung über die [Boring-Cyborg-App](https://probot.github.io/apps/boring-cyborg/)
- Eine `.github/stale.yml` ist nicht gefordert: `nolte/gh-plumbing` hat die `commons-stale.yml`, die sie erweitert hat, am 2021-12-26 gelöscht (`11deb9e`), sodass die Datei nur auf eine fehlende Quelle zeigen kann. Die automatische Behandlung inaktiver Issues und Pull Requests ist eine Entscheidung je Repository außerhalb dieser Spec (#626)
- Issue-Templates unter `.github/` werden von `spec/project/github-issue-templates/` geregelt; diese Spec hebt sie nur hervor und listet ihre Form nie selbst auf
- Das Pull-Request-Template `.github/pull_request_template.md` wird von `spec/project/pull-request-workflow/` geregelt; diese Spec hebt es nur hervor und listet seine Form nie selbst auf
- **KANN [MAY]** einzelne Schlüssel aus den geerbten `commons-*.yml`-Dateien überschreiben, wenn der Bedarf eines Repositories von den Portfolio-Defaults abweicht; solche Überschreibungen schmal halten und neben der Änderung erklären

### Dokumentation
- **MUSS [MUST]** ein `docs/`-Verzeichnis als MkDocs-Quelle enthalten
- **MUSS [MUST]** eine `mkdocs.yml` im Repository-Wurzelverzeichnis enthalten
- **SOLLTE [SHOULD]** die Dokumentation über einen CI-Workflow veröffentlichen (zum Beispiel GitHub Pages)
- **MUSS [MUST]** `docs/` in per-Sprache-Unterverzeichnisse (`docs/en/`, `docs/de/`, …) gemäß `spec/project/mkdocs-structure/` §i18n und Parität organisieren, die das per-Sprache-Layout und die sprachübergreifende Datei-Baum-Parität für jedes Repository vorschreibt
- **SOLLTE [SHOULD]** die MkDocs-Site gemäß `spec/project/mkdocs-structure/` strukturieren, die die kanonische Navigation, Plugin-Basis, Per-Page-Struktur, i18n-Parität und Erweiterungs-Hooks für projekt-typ-spezifische Specs definiert; wenn ein Repository erstmalig gescaffoldet wird, **SOLLTE [SHOULD]** dieses Site-Skelett in seiner `mkdocs-structure`-konformen Form (dem per-Sprache-Baum, der Navigation und der Plugin-Basis) erzeugt werden statt als flacher `index.md`-Stub, damit neue Projekte von Anfang an in die Standard-Dokumentationsform booten

### Spezifikationen
- **MUSS [MUST]** ein `spec/`-Verzeichnis im Repository-Wurzelverzeichnis für Anforderungen, NFRs, Style Guides und Domänenwissen enthalten
- **SOLLTE [SHOULD]** `spec/` nach Themen-Unterordnern organisieren (zum Beispiel `req/`, `nfr/`, `ui-nfr/`, `style-guides/`, `knowledge/`), sobald mehr als eine Handvoll Specs existieren
- **KANN [MAY]** die Konvention des mehrsprachigen Spec-Skills (`<slug>/<lang>.md`) wiederverwenden, wenn das Projekt übersetzte Specs benötigt

### Projekt-Planungsartefakte (optional)
Das Portfolio führt Roadmap-, Sprint-, Feature- und Release-Artefakt-Datensätze als versionskontrolliertes Markdown unter einem Top-Level-Verzeichnis `project/`, sobald das Repository die Claude-getriebene Planungssuite nutzt (`roadmap-init`, `sprint-plan`, `feature-decompose` sowie die Skills `sprint-execute` / `sprint-review`, die diese Artefakte lesen). Die innere Form der einzelnen Artefakte ist jeweils durch eine eigene Spec geregelt (`roadmap`, `sprint`, `feature`, `release-artifact`); diese Spec deklariert nur das Verzeichnis-Layout, in dem sie liegen — damit ein Projektstruktur-Audit die Planungs-Oberfläche auch dann erkennt, wenn die genannten Skills noch nicht gelaufen sind.

- **KANN [MAY]** ein Top-Level-Verzeichnis `project/` für die Planungs-Artefakte enthalten; das Fehlen ist zulässig für Repositories, die die Planungs-Suite nicht nutzen
- **MUSS [MUST]**, wenn `project/` vorhanden ist, die Dateien wie folgt organisieren: `project/roadmap.md` (die Queue), `project/goals.md` (Vision plus Outcomes), `project/sprints/<NNNN>-<slug>.md` (eine Datei pro Sprint), `project/features/<slug>.md` (eine Datei pro Feature) und — sofern Out-of-Band-Releases auftreten — `project/release-artifacts/out-of-band/<NNNN>-<slug>.md` plus ein regeneriertes `project/release-artifacts/out-of-band/INDEX.md`; die jeweilige Datei-Form wird von den Specs `roadmap`, `sprint`, `feature` und `release-artifact` geregelt. Derselbe Baum enthält außerdem die Dateien, die Geschwister-Specs dort ablegen, jeweils von dieser Spec geregelt: `project/mission.md` (`mission`), `project/portfolio.yml` (`portfolio-management`), `project/requirements/<slug>.md` (`requirements-elicitation`), `project/test-strategy.md` (`test-pyramid-foundation`) und `project/blog-triggers/` (`blog-author-trigger`)
- **DARF NICHT [MUST NOT]** den `project/`-Baum unter `docs/` oder ein anderes Unterverzeichnis schachteln; die Planungs-Oberfläche ist ein Top-Level-Orientierungspunkt, parallel zu `spec/` und `tests/`
- **DARF NICHT [MUST NOT]** hier Regeln neu definieren, die von den Specs `roadmap`, `sprint`, `feature` oder `release-artifact` deklariert werden; dieser Abschnitt ist ausschließlich Layout

### Tests
- **MUSS [MUST]** ein `tests/`-Verzeichnis im Repository-Wurzelverzeichnis enthalten
- Für Claude-Code-Plugin-/Prompt-only-Repositories (das Layout `.claude-plugin/` + `skills/`) ohne Runtime-Quellcode ist `tests/` ein **SOLLTE [SHOULD]** statt eines **MUSS [MUST]**; die Validierungs-Oberfläche dieses Projekttyps ist die Frontmatter-/Contract-Prüfung (zum Beispiel `scripts/validate_skills.py`), verkabelt als `task test`-Target
- **SOLLTE [SHOULD]** die Struktur des Quellbaums innerhalb von `tests/` spiegeln
- **KANN [MAY]** End-to-End-Tests in einem eigenen Unterordner wie `tests/e2e/` ablegen

### Quellcode-Layout
- **MUSS [MUST]** den primären Quellcode unter einem der folgenden konventionellen Layouts ablegen:
  - `src/` für eine Einzweck-Bibliothek oder einen Einzweck-Dienst
  - `src/<component>/` je Teilprojekt in einem mehrteiligen Repository (zum Beispiel `src/backend/`, `src/frontend/`, `src/knowledge-service/`)
  - `custom_components/<name>/` für eine Home-Assistant-Custom-Integration
  - `.claude-plugin/` zusammen mit `skills/<name>/` (und optional `agents/<name>.md`) für ein Claude-Code-Plugin-Repository, bei dem Prompt- und Skill-Inhalte das primäre Lieferobjekt sind und kein Runtime-Quellcode existiert
  - `playbooks/` und ein Inventar-Baum (`inventories/<env>/` je Umgebung im Default-Profil *multi-environment-fleet* oder `inventory/` für das Profil *single-environment-bootstrap* gemäß `spec/ansible/playbook-development/` §Repository-Profile) sowie optional `group_vars/` und `host_vars/`, zusammen mit `ansible.cfg` und `requirements.yml` im Repository-Wurzelverzeichnis für ein Ansible-Bootstrap- bzw. Provisioning-Repository, dessen primäres Lieferobjekt Konfigurations- und Automatisierungs-Code ist und das keinen Runtime-Quellcode enthält. Ein Top-Level-`roles/` ist hier **profilabhängig, nicht bedingungslos**: das Default-Profil *multi-environment-fleet* **DARF NICHT [MUST NOT]** eines tragen (Rollen kommen über `requirements.yml`), und nur das Profil *single-environment-bootstrap* **KANN [MAY]** gerätespezifische Inline-Rollen unter `roles/<name>/` halten. Die Ansible-Standardkonventionen lassen sich nicht in eine `src/`-Hülle umpacken, ohne die Default-Rollen- und Inventory-Suche von `ansible-playbook` zu brechen
  - die Galaxy-konformen Rollen-Verzeichnisse (`defaults/`, `vars/`, `tasks/`, `handlers/`, `templates/`, `files/`, `meta/`) im Repository-Wurzelverzeichnis für ein eigenständiges Ansible-Rollen-Repository gemäß `spec/ansible/role-development/`, optional als Collection unter `<namespace>/<collection>/roles/<role>/` verpackt, wenn mehrere verwandte Rollen zusammen ausgeliefert werden; wie bei der Playbook-Variante lässt sich das Layout eines Rollen-Repos nicht in eine `src/`-Hülle umpacken, ohne Ansibles Rollen-Suche zu brechen
- **DARF NICHT [MUST NOT]** primäre Quellcode-Dateien lose im Repository-Wurzelverzeichnis halten; dort dürfen nur Tooling-Konfigurationen, Metadaten und kleine Skripte liegen; die zwei Ansible-Varianten oben (Playbook-/Provisioning-Repository und eigenständiges Rollen-Repository) sind eine bewusste Ausnahme von dieser Regel
- **KANN [MAY]** einen `scripts/`- und/oder `tools/`-Ordner für repository-lokale Automatisierungs-Helfer enthalten

### Python-Entwicklung (optional)
- **MUSS [MUST]** alle Python-Projekt-Abhängigkeiten innerhalb einer projektlokalen Python-Virtual-Environment installieren und ausführen, unabhängig davon, ob diese über `python -m venv`, `uv venv`, `virtualenv` oder ein gleichwertiges Werkzeug erzeugt wird; systemweite oder user-globale Installation von Projekt-Abhängigkeiten ist nicht erlaubt
- **MUSS [MUST]** das lokale Virtual-Environment-Verzeichnis (typischerweise `.venv/`) aus der Versionskontrolle heraushalten, indem es in der `.gitignore` gelistet ist
- **MUSS [MUST]** eine `pyproject.toml` enthalten (im Repository-Wurzelverzeichnis bei einem Einzweck-Repository oder unter jeder `src/<component>/` in einem mehrteiligen Repository), die `[build-system]`, Projekt-Metadaten (`name`, `version`, `license`, `authors`, `classifiers`, `urls`) und Python-Tooling-Konfiguration (`[tool.ruff]`, `[tool.pytest.ini_options]` und Ähnliches) deklariert; `pyproject.toml` trägt Distributions-Metadaten und Tooling-Konfiguration, während Laufzeit-Abhängigkeiten in `requirements.txt` (siehe unten) verbleiben, damit sich die beiden Dateien nicht überlappen
- **MUSS [MUST]** direkte Laufzeit-Abhängigkeiten in einer `requirements.txt` pflegen — im Repository-Wurzelverzeichnis bei einem Einzweck-Repository oder unter `src/<component>/requirements.txt` je Komponente in einem mehrteiligen Repository; das Laufzeit-Installationsset wird aus `requirements.txt` bezogen, nicht aus einem `[project.dependencies]`-Block in `pyproject.toml`
- **SOLLTE [SHOULD]** Entwicklungs- und nur-für-Tests-Abhängigkeiten getrennt in einer `requirements-dev.txt` (bzw. `src/<component>/requirements-dev.txt`) führen, damit Produktiv-Installationen kein Tooling mitziehen
- **SOLLTE [SHOULD]** Taskfile-Targets (zum Beispiel `task install`, `task test`, `task lint`) so verkabeln, dass sie das projektlokale Virtual-Environment erzeugen oder nutzen und in dieses installieren, damit lokale und CI-Ausführung denselben Einstiegspunkt teilen
- **MUSS [MUST]** überall dort, wo ein Taskfile-Target oder Skript das projektlokale Virtual-Environment aufsetzt, jedes Abhängigkeits-Set aus seinem committeten gehashten Lock (siehe §Format der Requirements-Dateien unten) mit `pip install --require-hashes -r <set>.lock.txt` (oder einem gleichwertigen hash-erzwingenden Install wie `uv pip install --require-hashes`) installieren, nie aus der ungepinnten `requirements*.txt`-Eingabe. Ein Install ohne Hash-Prüfung baut jede Umgebung aus dem, was der Paket-Index an diesem Tag ausliefert, und CI führt dasselbe Target aus, das `spec/project/continuous-integration/` §C bereits auf einen committeten Lock verpflichtet. Ein reiner Kommentar-Platzhalter (siehe §Format der Requirements-Dateien) hat keinen Lock und wird direkt installiert, ebenfalls mit `--require-hashes`, sodass der erste Pin, der ohne Lock darin landet, den Install scheitern lässt, statt ungeprüft durchzugehen
- **DARF NICHT [MUST NOT]** im Rahmen dieses Aufsetzens `pip` oder ein anderes Werkzeug ohne Hash-Prüfung aus dem Index aktualisieren oder installieren (zum Beispiel `pip install --upgrade pip` oder das Einspielen von `pip` in ein `uv venv` per `--seed`). Das `pip`, das `python -m venv` mitbringt, unterstützt die Hash-Prüfung, und ein `uv venv` braucht kein `pip`, wenn die Sets mit `uv pip install` installiert werden; daher ist jeder dieser Abrufe der einzige ungeprüfte Schritt in einem ansonsten gehashten Aufsetzen
- **SOLLTE [SHOULD]** diesen Installs `--only-binary :all:` mitgeben, damit eine Abhängigkeit ohne Wheel den Install abbricht, statt aus einer Quelldistribution zu bauen, deren Build-Backend pip ohne Hashes abruft; ein Set, das einen Quell-Build braucht, hält diese Ausnahme neben seinem Install-Befehl fest

### Format der Requirements-Dateien (optional, gilt sofern `requirements*.txt` vorhanden ist)
Diese Regeln gelten für jede `requirements.txt` und `requirements-dev.txt`, die unter dieser Spec geschrieben werden, sowie für die zugehörigen Locks und die Renovate-Verdrahtung, und existieren, damit Scaffolding und Drift-Prüfungen die Datei-Struktur validieren können — nicht nur ihre Existenz.

- **MUSS [MUST]** jede Abhängigkeit auf einer eigenen Zeile mit explizitem Versions-Spezifizierer auflisten (zum Beispiel `pkg>=1.2`, `pkg==1.2.3` oder `pkg~=1.2`); reine Paketnamen ohne Spezifizierer sind nicht erlaubt, weil sie transitive Auflösung still über Installationen hinweg driften lassen
- **DARF NICHT [MUST NOT]** `requirements-dev.txt` über eine `-r requirements.txt`-Direktive (oder das gleichwertige `--requirement`) an `requirements.txt` anketten; das Taskfile-Muster aus dem Abschnitt oben installiert beide Sets unabhängig, sodass die Verkettung redundant ist, den Dev-only-Vertrag verwischt und einer versehentlich veralteten Runtime-Liste still folgt
- **MUSS [MUST]** jedes `requirements*.txt`-Set, das das Aufsetzen des Virtual-Environments installiert und das mindestens eine Abhängigkeit listet, mit einem daneben committeten Lock paaren, benannt `<set>.lock.txt` (zum Beispiel `requirements.lock.txt`, `requirements-dev.lock.txt`) und aus dieser Eingabe mit Hashes erzeugt (`uv pip compile <set>.txt --output-file=<set>.lock.txt --generate-hashes` oder `pip-compile <set>.txt --output-file=<set>.lock.txt --generate-hashes`), sodass jede gepinnte Distribution, transitive eingeschlossen, einen `--hash` trägt. Die `.txt`-Eingabe bleibt die von Hand gepflegte Liste; der Lock wird aus ihr neu erzeugt und nie von Hand bearbeitet. Die obigen Regeln zu Versions-Spezifizierern und Verkettung gelten für diese Eingabe, nicht für den erzeugten Lock. Ein Lock löst ohne weitere Angabe für eine Plattform und eine Python-Version auf, und eine Abhängigkeit, die nur eine andere Plattform oder Version braucht, fehlt dann darin, was `--require-hashes` dort zu einem gescheiterten Install macht; das Ziel wird mit `uv pip compile --python-version` festgelegt (oder `pip-compile` unter dem Ziel-Interpreter ausgeführt), oder `uv pip compile --universal` genutzt, wo Mitwirkende und CI sich unterscheiden
- **MUSS [MUST]** den erzeugten Header des Locks so halten, dass er seine Ausgabe in der Form `--output-file=<lock>` nennt, nicht `-o <lock>`: Renovates `pip-compile`-Manager aktualisiert einen Lock, indem er den Befehl aus diesem Header erneut ausführt, und überspringt einen Lock, dessen Header die Kurzform nutzt, sodass sich seine Pins nie bewegen würden
- **SOLLTE [SHOULD]** Renovates `pip-compile`-Manager für die Locks aktivieren (er erfasst standardmäßig keine Datei, daher muss `managerFilePatterns` sie nennen) und den Manager `pip_requirements` für die Locks und ihre `.txt`-Eingaben abschalten, der sonst einen einzelnen Pin anhebt, ohne den Lock neu zu erzeugen; ohne beides bleibt der Lock trotz korrektem Header unaktualisiert
- **KANN [MAY]** `#`-Kommentarzeilen für Header, Begründungen oder Upstream-Tracking-Verweise verwenden; eine ausschließlich aus Kommentaren bestehende `requirements.txt` ist als temporärer Platzhalter zulässig, solange noch keine Laufzeit-Abhängigkeit publiziert ist (zum Beispiel ein SDK vor seinem Release), aber der Platzhalter **MUSS [MUST]** durch echte Einträge ersetzt werden, sobald die erste Laufzeit-Abhängigkeit gelandet ist

### Home-Assistant-Integrationen (optional)
- **KANN [MAY]** eine `hacs.json` im Repository-Wurzelverzeichnis enthalten, wenn das Repository eine HA-Custom-Integration ausliefert
- **MUSS [MUST]** Integrations­code in `custom_components/<domain>/` ablegen und dabei die lowercase-ASCII-HA-Domain der Integration als Ordnernamen verwenden, wenn `hacs.json` vorhanden ist
- **KANN [MAY]** eine `info.md` für HACS-gerenderte Repository-Metadaten enthalten

### Containerisierung und Orchestrierung (optional)
- **KANN [MAY]** eine `docker-compose.yml` (sowie Varianten wie `docker-compose.e2e.yml`, `docker-compose.release.yml`) zum lokalen Hochfahren des Stacks enthalten
- **KANN [MAY]** einen `docker/`-Ordner mit per-Service-Dockerfiles und Build-Kontexten enthalten
- **KANN [MAY]** `helm/` und `skaffold.yaml` für Kubernetes-basierte Entwicklungs-Loops enthalten
- **MUSS [MUST]** eine `.env.example` bereitstellen, die jede benötigte Umgebungsvariable dokumentiert, wenn der Stack über Env-Dateien konfiguriert wird
- **DARF NICHT [MUST NOT]** eine reale `.env` in die Versionskontrolle einchecken; `.env` **MUSS [MUST]** in der `.gitignore` stehen

### Branding und Assets (optional)
- **KANN [MAY]** einen `brand/`-Ordner für Brand-Quell-Assets (Logos, Banner) enthalten, auf die Dokumentation oder README verweisen

## Akzeptanzkriterien
- [ ] `README.md`, `.gitignore`, `CLAUDE.md`, `.pre-commit-config.yaml` und `renovate.json5` (oder, nur wo JSON5-Tooling nicht verfügbar ist, `renovate.json`) existieren im Repository-Wurzelverzeichnis
- [ ] Die `README.md` stellt das Projekt vor, gibt eine Feature-Übersicht und einen Quickstart und verweist auf die vollständige Dokumentation
- [ ] Die `CLAUDE.md` dokumentiert die KI-gestützten Entwicklungskonventionen, Architektur-Hinweise und Kommando-Einstiegspunkte des Repositories
- [ ] `CLAUDE.md` und `.claude/` entsprechen dem, was das Repository tatsächlich verwendet: jeder Pfad, jedes Kommando, jeder Skill und jeder Agent, auf den sie verweisen, lässt sich auflösen, und keine Beschreibung widerspricht dem aktuellen Stand
- [ ] Die `.pre-commit-config.yaml` konfiguriert die für den Stack relevanten Linter und Formatter, jeweils auf eine feste Version gepinnt
- [ ] `renovate.json5` (oder `renovate.json`) erweitert `github>nolte/gh-plumbing//renovate-configs/common#<tag>`, gepinnt an einen Release-Tag und nicht an einen beweglichen Branch
- [ ] Repository-spezifische Überschreibungen in der Renovate-Konfiguration bleiben schmal (typischerweise Package-Gruppierungen oder Automerge-Regeln), oder die Abweichung und ihr Grund sind festgehalten
- [ ] Die Renovate GitHub App (Slug `renovate`) ist auf dem Repository installiert — verifizierbar über die Repository-Auswahl der App, ein Dependency-Dashboard-Issue oder Renovate-PRs, die die App weiterhin aktualisiert, oder das Mend-Renovate-Dashboard unter `https://developer.mend.io/github/<owner>/<repo>`
- [ ] `.claude/` existiert und enthält mindestens eines von `agents/`, `skills/`, `commands/` oder einer `settings*.json`-Datei
- [ ] `.github/workflows/` enthält mindestens eine Workflow-Datei
- [ ] Die Workflows rufen Lint-, Test- und Docs-Kommandos über Taskfile-Targets auf, oder die Abweichung und ihr Grund sind festgehalten
- [ ] `.github/workflows/` enthält jeden Workflow, den `spec/project/branching-model/` §Erforderliche GitHub-Workflows auflistet (aktuell `release-drafter.yml`, `release-publish.yml`, `release-cd-refresh-master.yml`, `automerge.yaml`), jeweils verkabelt mit dem passenden wiederverwendbaren `nolte/gh-plumbing`-Workflow
- [ ] Wo `mkdocs.yml` vorhanden ist, existiert `.github/workflows/release-cd-deliver-docs.yml`, triggert auf `release: [published]` und ruft `nolte/gh-plumbing/.github/workflows/reusable-mkdocs.yaml` auf, oder die Abweichung und ihr Grund sind festgehalten
- [ ] Jede Referenz in `.github/workflows/` auf einen wiederverwendbaren Workflow außerhalb des Repositories ist an einen vollständigen Commit-Digest mit einem nachgestellten Kommentar gepinnt, der den Release-Tag nennt, nicht an einen bloßen Tag oder einen beweglichen Branch
- [ ] `.github/settings.yml` ist vorhanden und erweitert `nolte/gh-plumbing:.github/commons-settings.yml` (oder die gleichwertige Kurzform); abgesehen von erlaubten Überschreibungen geerbter Schlüssel enthält sie nur repository-spezifische Felder wie `name`, `description`, `homepage` und `topics`
- [ ] Die Live-Einstellungen des GitHub-Repositories stimmen mit `.github/settings.yml` einschließlich der geerbten Defaults überein; eine Änderung über die GitHub-UI wird in die Datei zurückgeführt
- [ ] Jedes Label-`description`-Feld in `.github/settings.yml` und der geerbten `commons-settings.yml` ist höchstens 100 Zeichen lang
- [ ] `.github/release-drafter.yml` ist vorhanden und erweitert `nolte/gh-plumbing:.github/commons-release-drafter-v8.yml`
- [ ] `.github/boring-cyborg.yml` ist vorhanden und erweitert `nolte/gh-plumbing:.github/commons-boring-cyborg.yml`, oder die Abweichung und ihr Grund sind festgehalten
- [ ] `Taskfile.yml` oder `Taskfile.yaml` ist vorhanden und `task --list` listet Test-, Lint- und Docs-Ziele auf
- [ ] In einem Repository mit Lint-, Typecheck- oder Testcode zeigt `task --list` zusätzlich das aggregierte Ziel `check`
- [ ] Auf einem frischen Klon erzeugt `task setup` allein die projektlokale Umgebung und installiert Hooks und Abhängigkeiten, oder die Abweichung und ihr Grund sind festgehalten
- [ ] `docs/` und `mkdocs.yml` existieren und `mkdocs build` läuft fehlerfrei durch
- [ ] `docs/` ist in per-Sprache-Unterverzeichnisse (`docs/en/`, `docs/de/`, …) gegliedert, die `spec/project/mkdocs-structure/` §i18n und Parität erfüllen
- [ ] Die MkDocs-Site folgt `spec/project/mkdocs-structure/`, und ein neu gescaffoldetes Repository startet mit diesem Site-Skelett (per-Sprache-Baum, Navigation und Plugin-Basis) statt mit einem flachen `index.md`-Stub, oder die Abweichung und ihr Grund sind festgehalten
- [ ] Ein CI-Workflow veröffentlicht die Dokumentations-Site, oder die Abweichung und ihr Grund sind festgehalten
- [ ] `spec/` existiert im Repository-Wurzelverzeichnis
- [ ] Sobald mehr als eine Handvoll Specs existieren, ist `spec/` nach Themen-Unterordnern organisiert, oder die Abweichung und ihr Grund sind festgehalten
- [ ] `tests/` existiert im Repository-Wurzelverzeichnis; einem Claude-Code-Plugin-/Prompt-only-Repository (`.claude-plugin/` + `skills/`) ohne Runtime-Quellcode fehlt es nur, weil dessen `task test`-Target stattdessen eine Frontmatter-/Contract-Validierung ausführt (zum Beispiel `scripts/validate_skills.py`)
- [ ] `tests/` spiegelt die Struktur des Quellbaums, oder die Abweichung und ihr Grund sind festgehalten
- [ ] Primärer Quellcode liegt unter `src/`, `src/<component>/`, `custom_components/<name>/`, `.claude-plugin/` + `skills/<name>/`, **oder** das Repository ist ein Ansible-Bootstrap-/Provisioning-Repository mit `playbooks/`, `ansible.cfg`, `requirements.yml` und dem Inventar-Baum seines Profils im Wurzelverzeichnis (`inventories/<env>/` im Multi-Environment-Profil, `inventory/` und optional Top-Level-`roles/` nur im Profil `single-environment-bootstrap`), **oder** ein Ansible-Rollen-Repository mit den Galaxy-Rollen-Verzeichnissen im Wurzelverzeichnis oder, als Collection verpackt, unter `<namespace>/<collection>/roles/<role>/`; nicht lose im Wurzelverzeichnis
- [ ] Wenn das Repository Python-Quellcode enthält (`*.py`-Dateien, `custom_components/<name>/` oder `pyproject.toml`), ist eine `requirements.txt` im Repository-Wurzelverzeichnis (Einzweck) oder unter jeder Python-führenden `src/<component>/` (mehrteilig) vorhanden und listet jede direkte Laufzeit-Abhängigkeit, und die Laufzeit-Installation bezieht ihre Abhängigkeiten aus ihr, über deren gehashtes Lock, wo eines existiert, statt aus einem `[project.dependencies]`-Block in `pyproject.toml`; ein reiner Kommentar-Platzhalter besteht nur, bis die erste Laufzeit-Abhängigkeit landet
- [ ] Entwicklungs- und nur-für-Tests-Abhängigkeiten stehen in einer getrennten `requirements-dev.txt` (bzw. `src/<component>/requirements-dev.txt`), nicht in `requirements.txt`, oder die Abweichung und ihr Grund sind festgehalten
- [ ] Wenn das Repository Python-Quellcode enthält, existiert eine `pyproject.toml` im Repository-Wurzelverzeichnis (Einzweck) oder unter jeder `src/<component>/` (mehrteilig) und deklariert `[build-system]`, Projekt-Metadaten und alle verwendete Python-Tooling-Konfiguration
- [ ] Wenn das Repository Python-Quellcode enthält, schließt `.gitignore` das lokale Virtual-Environment-Verzeichnis (zum Beispiel `.venv/`) aus
- [ ] Python-Projekt-Abhängigkeiten werden nur innerhalb einer projektlokalen Virtual-Environment installiert und ausgeführt; kein Taskfile-Target, Skript, Workflow oder dokumentiertes Kommando installiert sie systemweit oder user-global
- [ ] Taskfile-Targets, die die Python-Abhängigkeiten brauchen (zum Beispiel `task install`, `task test`, `task lint`), erzeugen oder nutzen diese Umgebung und installieren in sie, oder die Abweichung und ihr Grund sind festgehalten
- [ ] Wenn `requirements.txt` oder `requirements-dev.txt` vorhanden ist, trägt jede Nicht-Kommentar- und Nicht-Leerzeile einen Versions-Spezifizierer (keine reinen Paketnamen)
- [ ] Wenn `requirements-dev.txt` vorhanden ist, enthält es keine `-r requirements.txt`-Direktive (oder `--requirement`-Direktive)
- [ ] Wenn ein Taskfile-Target oder Skript das projektlokale Virtual-Environment aufsetzt, installiert es jedes Abhängigkeits-Set aus dessen `*.lock.txt` oder aus einem reinen Kommentar-Platzhalter mit `--require-hashes` oder einem gleichwertigen hash-erzwingenden Install und holt weder `pip` noch ein anderes Werkzeug ohne Hash-Prüfung aus dem Index
- [ ] Jeder dieser Installs übergibt `--only-binary :all:`, oder die Ausnahme ist neben seinem Install-Befehl festgehalten
- [ ] Jedes `requirements*.txt`-Set, das dieses Aufsetzen installiert und das mindestens eine Abhängigkeit listet, hat daneben einen committeten `<set>.lock.txt`, der aus diesem Set erzeugt und nie von Hand bearbeitet ist, in dem jede gepinnte Distribution einen `--hash` trägt und dessen Header seine Ausgabe mit `--output-file=` nennt
- [ ] Renovates `pip-compile`-Manager ist mit einem `managerFilePatterns`-Eintrag aktiviert, der die Locks erfasst, und sein Manager `pip_requirements` ist für die Locks und ihre `.txt`-Eingaben abgeschaltet, oder die Abweichung und ihr Grund sind festgehalten
- [ ] Wenn der Stack über Env-Dateien konfiguriert wird, dokumentiert eine `.env.example` jede benötigte Umgebungsvariable
- [ ] Git verfolgt keine reale `.env`, und ein wörtlicher `.env`-Eintrag erscheint in der `.gitignore`
- [ ] Wenn eine `hacs.json` vorhanden ist, existiert `custom_components/<domain>/` und stimmt mit der HA-Integrations-Domain überein
- [ ] Wenn `project/` vorhanden ist, liegen die Planungs-Artefakte unter dem Layout `project/roadmap.md`, `project/goals.md`, `project/sprints/<NNNN>-<slug>.md`, `project/features/<slug>.md` oder `project/release-artifacts/out-of-band/<NNNN>-<slug>.md` (mit `project/release-artifacts/out-of-band/INDEX.md`, sofern mindestens ein Out-of-Band-Eintrag existiert); die Geschwister-Spec-Dateien `project/mission.md`, `project/portfolio.yml`, `project/requirements/<slug>.md`, `project/test-strategy.md` und `project/blog-triggers/` gehören zum Layout, und jeder andere geschachtelte oder alternative Ort schlägt die Validierung fehl
- [ ] §Projekt-Planungsartefakte (optional) dieser Spec deklariert nur das Verzeichnis-Layout und definiert keine Regel der Specs `roadmap`, `sprint`, `feature` oder `release-artifact` neu
- [ ] Die `README.md` zeigt CI-Status-Badges für die primären Workflows, oder die Abweichung und ihr Grund sind festgehalten
- [ ] Eine `LICENSE`-Datei existiert im Wurzelverzeichnis, wenn das Repository öffentlich oder zur Weiterverbreitung gedacht ist; auch jedes andere Repository hat eine, oder die Abweichung und ihr Grund sind festgehalten
- [ ] `git check-ignore .audits/issue-orchestrate/0/analysis.md .audits/issue-batch-integration/probe/analysis.md` gibt nichts aus (Exit 1)

## Offene Fragen
- Soll die Spec zusätzlich die Community-Health-Dateien `CODEOWNERS`, `SECURITY.md` und `SUPPORT.md` für `.github/` vorschreiben? Issue-Templates (`github-issue-templates`) und das Pull-Request-Template (`pull-request-workflow`) sind nun durch eigene Specs abgedeckt; die verbleibenden Community-Health-Dateien `CODEOWNERS` / `SECURITY.md` / `SUPPORT.md` gehören hierher und bleiben offen.
