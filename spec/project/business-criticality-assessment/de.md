# Bewertung der fachlichen Kritikalität

Status: draft
Portfolio-Scope: portfolio

## Kontext

Ein Team behandelt alle Anforderungen gleich, bis etwas eine Wahl erzwingt: welche Fälle zuerst getestet werden, ob eine Abdeckungslücke ausgeliefert werden darf, welcher Fehler heute Nacht behoben wird. Ohne gemeinsame Bewertung wird jede dieser Entscheidungen einzeln getroffen, von denen, die gerade im Raum sind, und mit einer jeweils anderen Vorstellung davon, was zählt. Dieselbe Anforderung ist in der Release-Planung „darf nicht brechen" und in der Testplanung „nice to have". Es fehlt **eine Bewertung dessen, was es kostet, wenn eine Fachanforderung nicht erfüllt ist**: einmal getroffen, festgehalten und von jedem Teilprozess gelesen, der seinen Aufwand abstufen muss.

Diese Spec definiert diese Bewertung. Sie regelt, wie jede Fachanforderung auf drei Auswirkungsdimensionen **bewertet** wird, wie aus den Bewertungen nach einer festen Regel eine **Kritikalitätsstufe** abgeleitet wird, wie die Stufen auf die Capabilities **verdichtet** werden, zu denen die Anforderungen gehören, wo das Ergebnis **festgehalten** wird (`project/criticality/<slug>.md`), und, als ihre zweite Hälfte, **was danach mit einer Bewertung geschieht**: welche Teilprozesse sie lesen und was jeder davon je Stufe anders macht (§G).

Die Konstruktion folgt drei etablierten Praktiken. Risikobasiertes Testen versteht die Höhe eines Risikos als Funktion von Eintrittswahrscheinlichkeit und Auswirkung und bestimmt damit die Testintensität [R9]. Die Fehlermöglichkeits- und Einflussanalyse bewertet die Schwere einer Auswirkung getrennt davon, wie oft ihre Ursache auftritt, und gewichtet die Schwere am höchsten, wenn sie entscheidet, wo gehandelt wird [R10]. Die Software-Zulassung in der Luftfahrt leitet eine Stufe aus der Schwere der Ausfallbedingung ab und skaliert die Zahl der Verifikationsziele mit dieser Stufe [R11]. Alle drei halten **Auswirkung** und **Eintrittswahrscheinlichkeit** auseinander, und alle drei lassen die Stufe die Strenge der späteren Arbeit bestimmen. Diese Spec bewertet nur die Auswirkung. Die externen Quellen wurden am 2026-12-10 abgerufen; §Quellen hält fest, was erreichbar war und was nicht.

Abgrenzung: Für welche Funktionen die Anwendung existiert, entscheidet `spec/project/core-function-identification/` [R1], und diese Spec konsumiert dieses Ergebnis. Anforderungen stammen aus `spec/project/requirements-elicitation/` [R2]. Die Eintrittswahrscheinlichkeit und damit das volle Risiko einer Änderung oder eines Testfalls bleibt beim Konsumenten, der sie braucht, zuerst bei `spec/project/test-cycle-case-determination/` [R3]. Den Bau-Reifegrad benotet `spec/project/capability-maturity-assessment/` [R4]. Die Pass/Fail-Entscheidung über einen Merge bleibt bei `spec/project/quality-gate/` [R5].

Leser: Teams, die eine abgestimmte Bewertung je Anforderung brauchen; die Autoren des künftigen Bewertungs-Skills; die Maintainer der in §G genannten Konsumenten-Specs, die die Auswirkungen in ihre eigenen Prozesse einbinden; Reviewer, die ein Kritikalitäts-Artefakt prüfen.

## Ziele

- Jede Fachanforderung trägt **eine Kritikalitätsstufe**, nach fester Regel aus festgehaltenen Bewertungen abgeleitet, sodass dieselbe Anforderung in jedem Teilprozess gleich gewichtet wird
- Die Stufe drückt **nur die Auswirkung** aus: was es kostet, wenn die Anforderung nicht erfüllt ist. Die Eintrittswahrscheinlichkeit bleibt bei den Konsumenten
- Ein Leser sieht, **was aus einer Stufe folgt**: Jeder betroffene Teilprozess ist benannt, zusammen mit dem, was er anders macht, und mit seinem Verantwortlichen
- Die Bewertung **baut auf den Kernfunktionen auf**, statt sie neu zu entscheiden, und markiert eine Bewertung, die ihnen widerspricht
- Schaden, der nichts mit dem Zweck der Anwendung zu tun hat (rechtlich, finanziell, Datenverlust), wird **auf einer eigenen Dimension** bewertet, sodass auch eine Anforderung an eine Nebenfunktion kritisch sein kann
- Die Bewertung ist eine **menschliche Entscheidung**: Werkzeuge schlagen vor, der Operator bestätigt
- Eine geänderte Bewertung ist **nachvollziehbar**: Eine Neubewertung zeigt, welche Stufen sich bewegt haben, warum, und welche Teilprozesse davon betroffen sind

## Nicht-Ziele

- **Kernfunktionen identifizieren.** Verantwortet [R1]; diese Spec nimmt die Capability-Klassen als gegeben
- **Eintrittswahrscheinlichkeit schätzen oder Risiko berechnen.** Wie wahrscheinlich ein Ausfall ist, hängt von der Änderung, dem Code und der Historie ab; Konsumenten wie [R3] kombinieren ihre eigene Wahrscheinlichkeit mit der hier definierten Stufe
- **Arbeit priorisieren.** Die Stufe ist eine Eingabe für die Reihenfolge in `spec/project/roadmap/` und `spec/project/sprint/`; sie ist nicht die Reihenfolge selbst
- **Das Quality Gate verändern.** Das Gate bleibt binär [R5]; keine Stufe lockert oder verschärft es (G8)
- **Bau-Reifegrad benoten.** Wie gut eine Capability gebaut ist, verantwortet [R4]; diese Spec liefert das Ziel, an dem sie gemessen wird (G3)
- **Die Konsumenten-Specs umschreiben.** §G benennt die Auswirkungen als die Seite dieser Spec am Vertrag; sie zu übernehmen, ist eine Änderung an jeder Konsumenten-Spec und wird dort vorgenommen

## Anforderungen

### P. Vorbedingungen

- P1. **Harte Vorbedingungen.** Bevor eine Anforderung bewertet wird, **MUSS [MUST]** ein Kernfunktions-Artefakt `project/core-functions/<slug>.md` [R1] existieren, und mindestens ein Anforderungs-Artefakt unter `project/requirements/` [R2] **MUSS [MUST]** existieren. Fehlt eines von beiden, **MUSS [MUST]** die Methode stoppen, **DARF NICHT [MUST NOT]** ein Artefakt schreiben und **MUSS [MUST]** die Fähigkeit benennen, die die fehlende Eingabe erzeugt (`core-function-identify`, `requirements-elicit`)
- P2. **Weiche Vorbedingungen.** Die Methode **SOLLTE [SHOULD]** Kernfunktions-Einträge mit dem Status `confirmed` und als `confirmed` gekennzeichnete Anforderungen vorfinden. Eine Bewertung, die auf einem `proposed`-Eintrag oder einer `assumed`-Anforderung ruht, **MUSS [MUST]** `proposed` bleiben, bis ein Operator sie für diese Anforderung entscheidet
- P3. Die Methode **MUSS [MUST]** alle Vorbedingungen vor der ersten Bewertung prüfen und **MUSS [MUST]** für jede festhalten, ob sie erfüllt war

### A. Einheit und Zuordnung

- A1. Die Bewertungseinheit **MUSS [MUST]** die einzelne **Fachanforderung** sein: ein Eintrag eines Anforderungs-Artefakts [R2], funktional oder nicht-funktional. Code-Artefakte, Tickets und Testfälle **DÜRFEN NICHT [MUST NOT]** bewertet werden
- A2. Jede Anforderung **MUSS [MUST]** den Capabilities zugeordnet werden, zu denen sie gehört, mit den Identifiern des Kernfunktions-Artefakts. Eine Anforderung, die mehrere Capabilities einschränkt, ohne zu einer zu gehören (etwa eine Sicherheits- oder Datenschutzregel), **MUSS [MUST]** als `cross-cutting` markiert werden und die Capabilities auflisten, die sie einschränkt
- A3. Eine Anforderung, die keiner Capability zugeordnet und nicht `cross-cutting` ist, ist ein Fehler in einer der beiden Eingaben. Die Methode **MUSS [MUST]** sie melden und **DARF NICHT [MUST NOT]** sie bewerten

### B. Die drei Auswirkungsdimensionen

- B1. Jede Anforderung **MUSS [MUST]** auf genau diesen drei Dimensionen bewertet werden, jeweils mit einer Ein-Satz-Begründung. Die Frage ist immer dieselbe: Was geschieht im Betrieb, wenn diese Anforderung nicht erfüllt ist?
  - **Ergebnis** (`outcome`): Was geschieht mit dem Ergebnis, für das eine Zielgruppe die Anwendung nutzt? `blocking` (eine primäre Zielgruppe erreicht es nicht), `degrading` (es wird erreicht, aber langsamer, unvollständig oder mit Mehraufwand), `cosmetic` (es wird unbeeinträchtigt erreicht)
  - **Schaden** (`harm`): Welcher Schaden entsteht über das verlorene Ergebnis hinaus? `severe` (ein Rechts- oder Regelverstoß, finanzieller Verlust, Schaden für eine Person oder nicht rückgängig zu machender Verlust oder Abfluss von Daten), `limited` (Schaden, der sich vollständig beheben lässt), `none`
  - **Workaround** (`workaround`): Wie kann die Zielgruppe das Ergebnis trotzdem erreichen? `none`, `costly`, `easy`
- B2. Nutzungshäufigkeit, Implementierungsaufwand und die Eintrittswahrscheinlichkeit eines Ausfalls **DÜRFEN NICHT [MUST NOT]** in eine der drei Bewertungen einfließen
- B3. Das Ergebnis `blocking` **MUSS [MUST]** nur für eine Anforderung festgehalten werden, die mindestens einer `core`- oder `enabling`-Capability zugeordnet ist. Bewertet der Operator eine Anforderung als `blocking`, die nur `supporting`-Capabilities zugeordnet ist, widersprechen sich die beiden Artefakte: Die Methode **MUSS [MUST]** den Widerspruch festhalten, die Bewertung bei `proposed` belassen und **SOLLTE [SHOULD]** empfehlen, die Kernfunktionen erneut zu prüfen
- B4. Wo der Workaround bereits im Kernfunktions-Artefakt vermerkt ist, **SOLLTE [SHOULD]** die Methode von diesem Vermerk ausgehen, statt erneut zu fragen

### C. Ableitung der Stufe

- C1. Jede Anforderung **MUSS [MUST]** genau eine von vier Stufen erhalten, abgeleitet aus ihren Bewertungen nach der ersten zutreffenden Regel:
  1. `vital`: Der Schaden ist `severe`, oder das Ergebnis ist `blocking` und der Workaround ist `none`
  2. `high`: Das Ergebnis ist `blocking`
  3. `moderate`: Das Ergebnis ist `degrading`, oder der Schaden ist `limited`
  4. `low`: alles Übrige
- C2. Die Stufe **MUSS [MUST]** aus den festgehaltenen Bewertungen folgen. Ein Operator, der mit einer Stufe nicht einverstanden ist, ändert eine Bewertung und ihre Begründung; eine Stufe, die ihren Bewertungen widerspricht, ist ein Fehler
- C3. Bewertungen **DÜRFEN NICHT [MUST NOT]** gemittelt oder gegeneinander aufgerechnet werden; die Regel in C1 lässt die schwerste Folge entscheiden
- C4. Die Stufennamen sind ein eigenes Vokabular. Sie **DÜRFEN NICHT [MUST NOT]** auf die Befund-Schweregrade aus `spec/claude/review-plan/` (Critical / Warning / Suggestion / Info) abgebildet werden, die Review-Befunde einstufen, nicht Anforderungen
- C5. Jede Capability **MUSS [MUST]** eine **verdichtete Stufe** erhalten: die höchste Stufe unter den ihr zugeordneten Anforderungen, `cross-cutting`-Anforderungen eingeschlossen

### D. Menschliche Entscheidung

- D1. Bewerten ist ein Urteil. Werkzeuge **KÖNNEN [MAY]** Bewertungen vorschlagen; eine Bewertung **DARF NICHT [MUST NOT]** ohne ausdrückliche Operator-Entscheidung als `confirmed` festgehalten werden
- D2. Jede Anforderung **MUSS [MUST]** den Status `confirmed` oder `proposed` tragen, und ein Konsument **MUSS [MUST]** beide unterscheiden können, ohne die Begründungen zu lesen
- D3. Ein Konsument **MUSS [MUST]** eine `proposed`-Stufe als unentschieden behandeln: Er **KANN [MAY]** die strengere Behandlung anwenden und **DARF NICHT [MUST NOT]** eine `proposed`-Stufe heranziehen, um eine schwächere zu begründen

### E. Das Ergebnis-Artefakt

- E1. Das Ergebnis **MUSS [MUST]** nach `project/criticality/<slug>.md` geschrieben werden, mit dem Slug des konsumierten Kernfunktions-Artefakts
- E2. Der Kopf **MUSS [MUST]** den Scope, das Datum, das konsumierte Kernfunktions-Artefakt und die Anforderungs-Artefakte sowie das Ergebnis der Vorbedingungsprüfung (P3) benennen
- E3. Jeder Anforderungs-Eintrag **MUSS [MUST]** tragen: den Identifier der Anforderung und einen Verweis auf ihre Aussage, die zugeordneten Capabilities oder die `cross-cutting`-Markierung, die drei Bewertungen mit ihren Begründungen, das abgeleitete `level` und den `status`
- E4. Das Artefakt **MUSS [MUST]** eine Capability-Tabelle mit der Klasse [R1] und der verdichteten Stufe (C5) jeder Capability enthalten
- E5. Das Artefakt **MUSS [MUST]** einen Abschnitt enthalten, der je im Ergebnis vorkommender Stufe benennt, welche Auswirkungen aus §G gelten, sodass ein Leser sieht, was aus den Bewertungen folgt, ohne diese Spec zu öffnen
- E6. Das Artefakt **MUSS [MUST]** menschenlesbares Markdown sein, geordnet von `vital` nach `low`

### F. Was mit einer Bewertung über die Zeit geschieht

- F1. Eine Bewertung **MUSS [MUST]** neu vorgenommen werden, wenn sich ihre Anforderung ändert, wenn eine zugeordnete Capability im Kernfunktions-Artefakt umklassifiziert wird oder wenn der Operator es verlangt. Ein Produktionsvorfall, der zeigt, dass eine Bewertung zu niedrig war, **SOLLTE [SHOULD]** ebenfalls eine Neubewertung auslösen
- F2. Ein erneuter Lauf **MUSS [MUST]** berichten, welche Anforderungen hinzugekommen oder entfallen sind und welche Stufen sich bewegt haben, jeweils mit der geänderten Bewertung und ihrem Grund, statt das vorherige Ergebnis still zu ersetzen
- F3. Für jede Stufe, die sich bewegt hat, **MUSS [MUST]** der erneute Lauf die Auswirkungen aus §G benennen, die nun gelten oder nicht mehr gelten, sodass der Verantwortliche jedes betroffenen Teilprozesses aus dem Bericht von der Änderung erfährt
- F4. Eine Stufe **DARF NICHT [MUST NOT]** allein durch Werkzeuge gesenkt werden. Das Senken verlangt eine Operator-Entscheidung mit festgehaltenem Grund, und der Eintrag bleibt auf der höheren Stufe, bis diese Entscheidung getroffen ist
- F5. Das Artefakt **MUSS [MUST]** die Liste der Stufenänderungen mit Datum und Grund führen

### G. Auswirkungen auf Teilprozesse

- G0. Die folgenden Auswirkungen sind die Seite dieser Spec am Vertrag: was jeder Teilprozess mit einer Stufe tut, sobald er das Kritikalitäts-Artefakt liest. Eine Auswirkung bindet einen Teilprozess von dem Moment an, in dem dessen eigene Spec auf diese verweist. Am 2026-12-10 tut das keine Konsumenten-Spec: `grep -rl business-criticality-assessment spec/` liefert nur die Dateien dieser Spec selbst, die Kernfunktions-Spec und den Index `spec/README.md`. Bis ein Konsument eingebunden ist, wendet der Operator dessen Auswirkung aus dem Abschnitt E5 des Artefakts an. Wo kein Kritikalitäts-Artefakt existiert, verhält sich jeder Teilprozess wie bisher
- G1. **Anforderungserhebung** [R2]. Eine Anforderung auf `vital` oder `high`, die noch als `assumed` gekennzeichnet ist, **MUSS [MUST]** im Artefakt als offener Punkt aufgeführt werden und **SOLLTE [SHOULD]** per Teach-back bestätigt werden, bevor die Arbeit an ihr beginnt. Auf `moderate` und `low` hat eine `assumed`-Kennzeichnung hier keine Folge
- G2. **Testfallermittlung** [R3]. Die Stufe **MUSS [MUST]** als *Auswirkungs*-Faktor der risikobasierten Auswahl verwendet werden; die Wahrscheinlichkeit liefert der Konsument. Fälle für `vital`-Anforderungen werden zuerst ermittelt und **SOLLTEN [SHOULD]** Fehler- und Grenzfälle einschließen; `low`-Anforderungen **KÖNNEN [MAY]** beim Happy Path belassen werden
- G3. **Teststufen und Bau-Reifegrad** [R4], [R6]. Die verdichtete Stufe einer Capability setzt ihr **Ziel-Tier** in der Reifegrad-Bewertung: `vital` zielt auf Gold, `high` auf Silber, `moderate` auf Bronze, `low` auf keines. Eine Capability unter ihrem Ziel **SOLLTE [SHOULD]** als Lücke berichtet werden. Die Zuordnung ist ein Default, den ein Projekt ändern **KANN [MAY]**, solange eine höhere Stufe nie ein niedrigeres Ziel erhält
- G4. **Release-Regressionsumfang** [R7]. Ein fehlender verifizierender Test für einen betroffenen Bereich, der eine `vital`- oder `high`-Anforderung enthält, **MUSS [MUST]** als Release-Blocker ausgewiesen werden, nicht als akzeptiertes Risiko. Für `moderate` und `low` bleibt es bei der eigenen Wahl des Konsumenten zwischen Blocker und ausdrücklichem Risiko. Restrisiko-Vermerke **SOLLTEN [SHOULD]** nach Stufe geordnet werden. Die Stufe fügt nie einen Bereich hinzu, den das Change-Set nicht betrifft
- G5. **Code-Review** (`spec/project/source-code-review/`). Eine Änderung, die den Code einer `vital`-Capability berührt, **SOLLTE [SHOULD]** zusätzlich zum automatisierten Review ein menschliches Review erhalten, und Befunde zu `vital`- und `high`-Capabilities **SOLLTEN [SHOULD]** zuerst aufgeführt werden. Die Befund-Schweregrade selbst ändern sich nicht (C4)
- G6. **Planung** (`spec/project/roadmap/`, `spec/project/sprint/`, `spec/project/issue-orchestration/`). Die Stufe ist eine Eingabe für die Reihenfolge: Ein Fehler gegen eine `vital`-Anforderung und eine Reifegrad-Lücke (G3) an einer `vital`-Capability **SOLLTEN [SHOULD]** vor niedrigeren Stufen zur Planung gebracht werden. Die Stufe **DARF NICHT [MUST NOT]** als die Priorität selbst gelesen werden; Wert, Kosten und Abhängigkeiten bleiben Planungseingaben
- G7. **Observability und Error-Tracking** (`spec/project/monitoring-observability/`, `spec/project/error-tracking/`). Jede `vital`-Capability **SOLLTE [SHOULD]** ein eigenes Service-Level-Ziel und einen eigenen Alert haben, und die Triage-Frist für Fehler **SOLLTE [SHOULD]** für `vital` am kürzesten sein und **KANN [MAY]** schrittweise bis `low` gelockert werden
- G8. **Quality Gate** [R5]. Nicht betroffen. Eine Stufe **DARF NICHT [MUST NOT]** ein fehlgeschlagenes Gate entschuldigen und **DARF NICHT [MUST NOT]** eine Gate-Bedingung hinzufügen

### H. Portfolio-Scope und Vererbung

- H1. Diese Spec trägt `Portfolio-Scope: portfolio` und **MUSS [MUST]** gemäß `spec/project/portfolio-inherited-spec-layer/` [R8] by-reference vererbbar bleiben: Ein Consumer-Repository deklariert `inherits:` auf einem gepinnten Hub-`ref` und bewertet die Anforderungen seiner eigenen Anwendung gegen diesen Vertrag, ohne den Spec-Text zu kopieren
- H2. Der normative Inhalt **MUSS [MUST]** anwendungsunabhängig bleiben: Er schreibt die Dimensionen, die Ableitungsregel, den Artefakt-Vertrag und die Auswirkungen vor, nie eine feste Liste von Anforderungen oder Stufen für eine bestimmte Anwendung

## Akzeptanzkriterien

- [ ] `spec/project/business-criticality-assessment/` existiert mit `en.md` (kanonisch) und `de.md` (Übersetzung), trägt `Portfolio-Scope: portfolio` und ist in `spec/README.md` aufgeführt
- [ ] Ohne Kernfunktions-Artefakt oder ohne Anforderungs-Artefakt stoppt die Methode und schreibt nichts; Bewertungen, die auf `proposed`- oder `assumed`-Eingaben ruhen, bleiben `proposed` (P1–P3)
- [ ] Die Einheit ist die einzelne Fachanforderung, jede Capabilities zugeordnet oder als `cross-cutting` markiert; eine nicht zugeordnete Anforderung wird gemeldet, nicht bewertet (A1–A3)
- [ ] Die drei Dimensionen (Ergebnis, Schaden, Workaround) und ihre Werte sind definiert, jede Bewertung trägt eine Begründung, und Häufigkeit, Aufwand und Wahrscheinlichkeit sind ausgeschlossen (B1, B2)
- [ ] Eine `blocking`-Bewertung an einer Anforderung, die nur `supporting`-Capabilities zugeordnet ist, wird als Widerspruch festgehalten und bleibt `proposed` (B3)
- [ ] Die vier Stufen werden nach einer geordneten First-Match-Regel abgeleitet, ohne Mittelung, und bleiben von den Review-Befund-Schweregraden getrennt (C1–C4)
- [ ] Jede Capability erhält die höchste Stufe ihrer Anforderungen als verdichtete Stufe (C5)
- [ ] Keine Bewertung ist ohne Operator-Entscheidung `confirmed`, und eine `proposed`-Stufe begründet nie eine schwächere Behandlung (D1–D3)
- [ ] Artefaktpfad, Kopf, Felder je Anforderung, Capability-Tabelle und der Abschnitt mit den Auswirkungen je Stufe sind spezifiziert (E1–E6)
- [ ] Die Auslöser einer Neubewertung sind benannt; ein erneuter Lauf berichtet bewegte Stufen mit den sich ändernden Auswirkungen; das Senken einer Stufe verlangt eine Operator-Entscheidung (F1–F5)
- [ ] Jeder betroffene Teilprozess ist mit seiner verantwortlichen Spec und seiner Auswirkung je Stufe benannt, die Bindungsregel ist angegeben, und das Quality Gate ist als nicht betroffen erklärt (G0–G8)
- [ ] Die Spec ist anwendungsunabhängig und by-reference vererbbar (H1, H2)
- [ ] EN- und DE-Version sind strukturell identisch (gleiche Überschriften, gleiche Anzahl an Anforderungen und Akzeptanzkriterien)

## Quellen

- Quellen abgerufen am 2026-12-10.
- [R1] `spec/project/core-function-identification/`: erzeugt `project/core-functions/<slug>.md` mit den Capability-Klassen, die diese Spec konsumiert
- [R2] `spec/project/requirements-elicitation/`: erzeugt die Anforderungs-Artefakte und die Kennzeichnung `confirmed` / `assumed`
- [R3] `spec/project/test-cycle-case-determination/`: verantwortet die risikobasierte Fallauswahl nach Wahrscheinlichkeit × Auswirkung
- [R4] `spec/project/capability-maturity-assessment/`: verantwortet die Tiers Bronze / Silber / Gold
- [R5] `spec/project/quality-gate/`: verantwortet das binäre Merge-Gate
- [R6] `spec/project/test-pyramid-foundation/`: verantwortet die Teststufen-Taxonomie
- [R7] `spec/project/release-regression-scope/`: verantwortet den Release-Regressionsumfang und seine Regel für Abdeckungslücken
- [R8] `spec/project/portfolio-inherited-spec-layer/`: definiert, wie ein Consumer-Repository diese Spec by-reference erbt
- [R9] ISTQB, Risikostufe und risikobasiertes Testen. Das offizielle Glossar wurde nicht abgerufen; der Eintrag stützt sich auf Sekundärkopien seiner Definitionen
  - Software Test Pilot, ISTQB-Glossareintrag „risk level": die Bedeutung eines Risikos, bestimmt durch seine Merkmale wie Wahrscheinlichkeit und Auswirkung (Secondary): <https://softwaretestpilot.com/istqb/glossary/risk-level>
  - `imbus`, ISTQB-Glossareintrag „product risk" (Secondary): <https://www.imbus.de/en/glossar/term/product-risk>
- [R10] AIAG & VDA FMEA Handbook, 1. Auflage 2019. Das Handbuch liegt hinter einer Bezahlschranke; der Eintrag stützt sich auf Sekundärbeschreibungen seiner getrennten Bewertungen für Schwere, Auftreten und Entdeckung und der Aufgabenpriorität, die die Schwere am höchsten gewichtet
  - IBM, Übersichtsartikel zu FMEA (Secondary): <https://www.ibm.com/think/topics/fmea>
  - `Umbrex`, „AIAG & VDA Seven-Step FMEA", mit dem Hinweis, dass die Aufgabenpriorität die Dringlichkeit des Handelns festlegt und keine Freigabeentscheidung ist (Secondary): <https://umbrex.com/resources/frameworks/automotive-mobility-frameworks/aiag-vda-seven-step-fmea/>
- [R11] RTCA DO-178C, Software-Level A bis E. Der Standard liegt hinter einer Bezahlschranke; der Eintrag stützt sich auf Sekundärtabellen, die die Level den Schweregraden der Ausfallbedingung zuordnen (catastrophic, hazardous, major, minor, no effect) und 71, 69, 62, 26 und 0 Ziele angeben
  - `Ansys`, Übersichtsartikel zu DO-178C (Secondary): <https://www.ansys.com/simulation-topics/what-is-do-178c>
  - Übersichtsartikel mit den Zielzahlen je Level (Secondary): <https://en.wikipedia.org/wiki/DO-178C>

## Offene Fragen

- **Einbindung der Konsumenten.** §G benennt die Auswirkungen, und G0 hält fest, dass noch keine Konsumenten-Spec auf diese verweist. Jede der in G1 bis G7 genannten Specs braucht eine eigene Änderung, um ihre Auswirkung zu übernehmen; welche zuerst eingebunden werden, ist nicht entschieden
- **Werkzeugform.** Naheliegend ist ein interaktives Skill (Arbeitsname `criticality-assess`) in `nolte-engineering`, neben `core-function-identify`. Ob es einen read-only Helfer braucht, der Anforderungen Capabilities zuordnet, ist offen, bis das Skill verfasst wird
- **Vier Stufen.** Vier Stufen und ihre Namen sind eine Ingenieursentscheidung. Ob ein Projekt sie auf drei reduzieren darf, ist offen, bis die Methode auf reale Anwendungen angewendet wurde
- **Schadensschwellen.** Was als `severe` finanzieller Verlust gilt, unterscheidet sich je Organisation. Die Spec benennt die Kategorien und überlässt die Beträge dem Operator; ob Projekte ihre eigenen Schwellen im Kopf des Artefakts festhalten sollen, ist offen
- **Wer bewertet.** Die Spec verlangt eine Operator-Entscheidung und sagt nicht, welche Rolle sie trifft. Für Anforderungen mit `severe`-Schaden kann ein Produkt- oder Compliance-Verantwortlicher die richtige Instanz sein; das ist offen
