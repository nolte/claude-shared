# Verifikations-Policy pro Repository

Status: accepted

## Context

Die Delivery-Skills (`issue-orchestrate`, `issue-batch-orchestrate`, `backlog-delivery-orchestrate`, `quality-gate`, `pull-request-create`, `pull-request-merge`) verifizieren eine Änderung auf dem Entwicklerrechner, bevor sie gepusht wird: `spec/project/pull-request-workflow/` §Vor-dem-Push-Prüfung, `spec/project/issue-orchestration/` §"Verifikation und Nachvollziehbarkeit" und `spec/project/issue-batch-integration/` verlangen, dass das Quality Gate grün ist, bevor der Pull Request öffnet. Für ein Repository, dessen schwere Stufen langsam sind oder Hardware brauchen, die dem Entwicklerrechner fehlt, ist diese Reihenfolge falsch: Eine VM-Suite von einer halben Stunde oder eine Testsuite, die lokal dreimal so lange läuft wie auf einem GitHub-Runner, hält den Lauf auf dem Entwicklerrechner fest und verdoppelt den CI-Lauf, der ohnehin folgt (Issue #777, Retrospektive zu `nolte/kamerplanter-appliance`; in diesem Repository braucht die volle Suite lokal etwa 18 Minuten und in CI etwa 6 Minuten, gemessen am 2026-12-10).

Heute sagt nichts den Skills, dass ein Repository seine schwere Verifikation auf GitHub haben will. Diese Spec ergänzt die `project/portfolio.yml` des Repositories um einen Key, der festlegt, wo die schweren Stufen laufen, und definiert, wie sich ein Delivery-Lauf bei jedem Wert verhält.

## Goals

- Ein Repository erklärt an einer Stelle, ob seine schwere Verifikation auf dem Entwicklerrechner oder in der CI des Pull Requests läuft.
- Unter `remote` führt ein Delivery-Lauf lokal nur die schnellen Stufen aus, pusht und lässt die CI die schweren Stufen auf dem Draft-Pull-Request ausführen; der Pull Request wird erst ready, wenn sie grün sind.
- Ein Repository ohne den Key verhält sich genau wie bisher.
- Eine Stufe, die kein Workflow ausführt, verschwindet nie stillschweigend: Der Lauf hält an und fragt.

## Non-Goals

- Signatur- oder Provenienz-Verifikation von Release-Artefakten; das ist `spec/project/artifact-signing/`, die „Verifikations-Policy“ in diesem anderen Sinn verwendet.
- Die Wahl, welche Stufen ein Repository hat oder wie die CI sie ausführt; das regeln `spec/project/quality-gate/` und `spec/project/continuous-integration/`.
- Eine Policy pro Stufe oder pro Branch. Der Key ist ein Wert pro Repository.

## Requirements

### Key

- **MUSS [MUST]** die Policy als Top-Level-Key `verification` in `project/portfolio.yml` deklarieren, mit dem Wert `local` oder `remote`; `portfolio/schemas/portfolio-manifest-v1.0.schema.yaml` weist jeden anderen Wert zurück.
- **MUSS [MUST]** ein Repository ohne `project/portfolio.yml` oder ohne den Key als `local` behandeln. Ein Delivery-Skill, der den Key liest, **DARF NICHT [MUST NOT]** scheitern oder nachfragen, wenn er fehlt.
- **MUSS [MUST]** den Key zu Beginn des Laufs aus der Arbeitskopie lesen, die ausgeliefert wird, und den Wert im Checkpoint oder Bericht des Laufs festhalten.

### Stufen

- **MUSS [MUST]** die Verifikationsstufen des Repositories in zwei Gruppen einteilen:
  - **schnelle Stufen**: Lint, Formatierung, Typprüfung und Schema-Validierung, also der `fast`-Umfang des Quality Gates (`spec/project/quality-gate/` §Auslöser);
  - **schwere Stufen**: Builds, jede Testsuite jeder Stufe (`spec/project/test-pyramid-foundation/`), Dokumentations-Builds sowie VM- oder Boot-Läufe (`spec/project/image-boot-verification/`).
- **MUSS [MUST]** unter `local` die heutige Reihenfolge beibehalten: Jede Stufe läuft lokal vor dem Push, wie es die in §Context genannten Specs verlangen.

### Auslieferung unter `remote`

- **MUSS [MUST]** die schnellen Stufen vor dem ersten Push lokal ausführen und **DARF NICHT [MUST NOT]** eine schwere Stufe lokal ausführen, außer als vom Operator genehmigte Ausnahme nach §Nicht abgedeckte Stufe.
- **MUSS [MUST]** den Branch pushen und den Pull Request als Draft öffnen, sobald die schnellen Stufen bestanden sind; die schweren Stufen laufen in der CI des Pull Requests auf diesem Draft.
- **MUSS [MUST]** den Pull Request als Draft halten, bis der Check jeder schweren Stufe auf dem Head-Commit grün ist, und ihn erst dann auf ready setzen und Automerge auslösen (`spec/project/pull-request-workflow/` §Automerge-Auslösungsprotokoll).
- **MUSS [MUST]** auf diese Checks über den einen Hintergrund-Watcher aus dem Wait-mode von `pull-request-merge` warten, der pro Zustandswechsel eine Statuszeile ausgibt (im Merge-Train von `backlog-delivery-orchestrate` ist das Train-Skript dieser Watcher); eine schwere Stufe, die ein Workflow nur per Dispatch ausführt, wird dispatcht und ebenfalls von diesem Watcher verfolgt.
- **MUSS [MUST]** eine rote schwere Stufe auf dem Draft wie jeden roten Required Check behandeln: mit `workflow-health-triage` klassifizieren und auf demselben Branch per Fix-forward beheben.
- **MUSS [MUST]** im seriellen Pull-Request-Ablauf (`spec/project/pull-request-workflow/` §Serieller Pull-Request-Fluss) eine Lane, deren schnelle Stufen bestanden sind, als `committed-locally` festhalten; ihre schweren Stufen laufen, sobald die Lane Kopf des Zugs ist und ihr Pull Request als Draft offen ist.

### Stufenabdeckung

- **MUSS [MUST]** vor dem ersten Push entscheiden, ob jede schwere Stufe, die die Änderung braucht, remote läuft, indem der Lauf `.github/workflows/` durchsucht: Eine Stufe ist abgedeckt, wenn ein vom Pull Request ausgelöster oder vom Lauf dispatchbarer Workflow den Befehl der Stufe aufruft (ihr `Taskfile.yml`-Target wie `task test` oder den Befehl, den das Quality Gate dafür ausführt).
- **MUSS [MUST]** einen Workflow-Job nur dann als Abdeckung der Stufe für den Draft werten, wenn er auf einem Draft-Pull-Request läuft: ein `pull_request`- oder `pull_request_target`-Trigger, dessen `types` (falls eingeschränkt) `opened` oder `synchronize` enthalten, und ein Job, dessen `if:` Drafts nicht überspringt; ein Befehl, der nur in einem Shell-Kommentar steht, deckt nichts ab. Ein dispatchbarer Workflow (`workflow_dispatch`), der die Stufe auf dem Draft nicht abdeckt, weil er keinen Pull-Request-Trigger hat, seine `types` Drafts ausschließen oder sein Job Drafts überspringt, deckt die Stufe per Dispatch ab.

### Nicht abgedeckte Stufe

- **MUSS [MUST]** unter `remote` anhalten, wenn eine schwere Stufe, die die Änderung braucht, keinen abdeckenden Workflow hat, und den Operator eine von zwei Antworten wählen lassen: die Stufe einmalig als Ausnahme lokal ausführen oder sie als `not-run` mit Begründung melden (das Vokabular von `spec/project/image-boot-verification/`).
- **DARF NICHT [MUST NOT]** eine nicht abgedeckte Stufe aus eigenem Antrieb lokal ausführen und **DARF NICHT [MUST NOT]** eine stehende Autorisierung des Laufs als diese Antwort werten.
- **MUSS [MUST]** eine `not-run`-Stufe mit ihrer Begründung in den Testing-Abschnitt des Pull Requests übernehmen.

### Bezug zu anderen Specs

- **MUSS [MUST]** von `spec/portfolio/portfolio-management/` referenziert werden, die den Rest von `project/portfolio.yml` definiert; allein diese Spec definiert den Key `verification`.
- Die Verifikationsanforderungen vor dem Push und vor dem Pull Request aus `spec/project/pull-request-workflow/`, `spec/project/issue-orchestration/`, `spec/project/issue-batch-integration/`, `spec/project/quality-gate/` und `spec/project/parallel-working-copies/` gelten unter `local` vollständig und unter `remote` in der Form von §Auslieferung unter `remote`; jede dieser Specs sagt das dort, wo sie die Anforderung stellt.

## Akzeptanzkriterien

- [ ] `project/portfolio.yml` akzeptiert `verification: local` und `verification: remote`, und die Schema-Validierung weist jeden anderen Wert zurück.
- [ ] Ein Repository ohne die Datei oder ohne den Key wird als `local` behandelt, und seine Delivery-Läufe verhalten sich wie bisher.
- [ ] Unter `remote` führt ein Delivery-Lauf lokal nur schnelle Stufen aus, öffnet den Pull Request als Draft und setzt ihn erst auf ready, wenn der Check jeder schweren Stufe grün ist.
- [ ] Unter `remote` hält eine schwere Stufe ohne abdeckenden Workflow den Lauf mit einer Frage an, die eine lokale Ausnahme oder eine `not-run`-Meldung anbietet; der Lauf führt sie nie aus eigenem Antrieb lokal aus.
- [ ] Die Verifikationsanforderungen vor dem Push und vor dem Pull Request der fünf Specs in §Bezug zu anderen Specs nennen die `remote`-Form, auf Englisch und Deutsch.

## Open Questions

- Soll eine spätere Version eine Überschreibung pro Stufe erlauben (zum Beispiel `remote` mit einer lokal festgehaltenen Stufe)? Außerhalb des Umfangs, bis ein Repository das braucht.
