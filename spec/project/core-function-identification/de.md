# Identifikation der Kernfunktionen

Status: draft
Portfolio-Scope: portfolio

## Kontext

Jede Aussage darüber, wie *kritisch* ein Teil einer Anwendung ist, ruht auf einer unausgesprochenen Voraussetzung: dass jemand entschieden hat, für welche Funktionen die Anwendung existiert. Ohne diese Entscheidung wird Kritikalität zu dem, was am lautesten vertreten wird, oder zu einer Ersatzgröße wie Nutzungshäufigkeit oder Codeumfang. Eine selten genutzte Funktion („aus dem Backup wiederherstellen", „die Jahresmeldung abgeben") kann der Grund sein, warum es die Anwendung gibt, und eine viel genutzte („das Farbschema ändern") kann verzichtbar sein. Es fehlt eine **wiederholbare Top-down-Methode**, die die **Kernfunktionen** der Anwendung benennt, jede einzeln begründet und das Ergebnis festhält, damit spätere Bewertungen eine gemeinsame Antwort konsumieren, statt sie neu zu entscheiden.

Diese Spec definiert diese Methode. Sie regelt, wie die fachlichen Capabilities der Anwendung gegen einen kleinen, festen Satz von Fragen **geprüft**, als `core`, `enabling` oder `supporting` **klassifiziert** und mit Begründung in `project/core-functions/<slug>.md` **festgehalten** werden. Sie fixiert die *Tests und den Vertrag*, nicht eine Funktionsliste: Jede Anwendung erzeugt ihren eigenen Satz.

Die Methode ist nicht frei erfunden. Drei etablierte Praktiken stellen dieselbe Frage aus verschiedenen Blickwinkeln: Das IT-Service-Management hebt die **Vital Business Function** hervor, den Teil eines Geschäftsprozesses, der für den Erfolg des Geschäfts kritisch ist [R6]; Site Reliability Engineering richtet seine Ziele an **Critical User Journeys** aus, den Interaktionen, die ein Nutzer ausführt, um ein Ergebnis zu erreichen [R7]; das Business-Continuity-Management führt eine **Business-Impact-Analyse** durch, um die priorisierten Aktivitäten zu bestimmen [R8]. Alle drei trennen das *Benennen der Funktionen, auf die es ankommt*, vom *Messen, wie sehr es auf sie ankommt*. Die externen Quellen wurden am 2026-12-10 abgerufen; §Quellen hält fest, was erreichbar war und was nicht.

Abgrenzung: Diese Spec identifiziert Kernfunktionen und endet dort. Die Einstufung, *wie* kritisch jede einzelne ist (Stufen, Auswirkung, Eintrittswahrscheinlichkeit), gehört in `spec/project/business-criticality-assessment/`, die das Artefakt dieser Spec konsumiert. Die Capability-Einheit und ihre Inventarregeln verantwortet `spec/project/capability-maturity-assessment/` [R1]; Zielgruppen `spec/project/audience-identification/` [R2]; Anforderungen `spec/project/requirements-elicitation/` [R3]; die Mission `spec/project/mission/` [R4] und die Ziele `spec/project/roadmap/`.

Leser: Teams, die eine abgestimmte Antwort auf die Frage „Wofür ist diese Anwendung da?" brauchen; die Autoren des Skills `core-function-identify` und der Kritikalitätsbewertung, die dessen Ergebnis konsumiert; Reviewer, die ein Kernfunktions-Artefakt prüfen.

## Ziele

- Die Kernfunktionen der Anwendung sind **ausdrücklich benannt** und festgehalten, sodass Kritikalität, Testauswahl und Regressionsumfang auf einer gemeinsamen Voraussetzung aufbauen statt auf privaten Annahmen
- Kernfunktionen werden **top-down** aus Mission, Zielen, Anforderungen und Zielgruppen identifiziert, nie bottom-up aus Codestruktur oder Nutzungszahlen
- Jede Klassifikation ist **durch festgehaltene Antworten** auf einen festen Satz von Tests begründet, sodass ein Leser sie nachvollziehen und anfechten kann
- Funktionen, die keine Zielgruppe für sich genommen schätzt, ohne die Kernfunktionen aber nicht laufen (Anmeldung, Persistenz), werden als **enabling** erfasst, damit sie nicht verloren gehen und nicht mit dem Zweck der Anwendung verwechselt werden
- Der Kernsatz bleibt **klein genug, um zu unterscheiden**: Ein Ergebnis, in dem fast alles Kern ist, trägt keine Information
- Die Methode **läuft nicht ohne geschriebenen Zweck** und markiert, was auf schwachen Eingaben ruht, als unentschieden, sodass das Ergebnis nie fester wirkt als seine Quellen
- Die Klassifikation ist eine **menschliche Entscheidung**: Werkzeuge schlagen vor, der Operator bestätigt
- Das Ergebnis ist **wiederholbar**: Ein späterer Durchlauf zeigt, was hinzugekommen, entfallen oder umklassifiziert ist

## Nicht-Ziele

- **Kritikalität einstufen.** Einer Kernfunktion Stufen, Auswirkungsklassen oder Wahrscheinlichkeiten zuzuweisen, ist der nächste Schritt und gehört in `spec/project/business-criticality-assessment/`; diese Spec liefert eine Dreier-Klassifikation, keine Skala
- **Priorisierung und Planung.** Die Entscheidung, was als Nächstes gebaut oder behoben wird, bleibt bei `spec/project/roadmap/` und `spec/project/sprint/`
- **Bau-Reifegrad benoten.** Wie vollständig, gut und überprüfbar eine Funktion gebaut ist, verantwortet `spec/project/capability-maturity-assessment/` [R1]
- **Anforderungen erheben oder Zielgruppen definieren.** Diese Spec konsumiert diese Artefakte [R2], [R3]; sie erzeugt sie nicht
- **Eine universelle Liste von Kernfunktionen.** Die Methode ist anwendungsunabhängig; die Funktionen stammen immer aus *dieser* Anwendung
- **Gating.** Das Artefakt ist beratende Eingabe; diese Spec blockiert keinen Merge und kein Release

## Anforderungen

### P. Vorbedingungen

- P1. **Harte Vorbedingung.** Mindestens eine **Zweckquelle** **MUSS [MUST]** existieren, bevor eine Capability geprüft wird: `project/mission.md`, `project/goals.md` oder mindestens ein Anforderungs-Artefakt unter `project/requirements/`. Existiert keine, **MUSS [MUST]** die Methode stoppen, **DARF NICHT [MUST NOT]** ein Artefakt schreiben und **MUSS [MUST]** die Fähigkeiten benennen, die eine Zweckquelle erzeugen (`mission-define`, `requirements-elicit`). Ohne Zweckquelle hat der Zwecktest (B1) nichts, worauf er zurückführen kann; deshalb ist dieses Gate hart, obwohl die Schwester-Specs [R1] nur weiche Gates kennen
- P2. Die Methode **DARF NICHT [MUST NOT]** P1 mit einem Zweck erfüllen, der aus Quellcode, einem README oder dem Gespräch abgeleitet ist; die Zweckquelle ist ein geschriebenes, prüfbares Artefakt
- P3. **Weiche Vorbedingungen.** Die Methode **SOLLTE [SHOULD]** (a) ein Zielgruppen-Artefakt [R2] vorfinden, das seine Zielgruppen einstuft, und (b) Anforderungs-Artefakte, deren Verständnis-Gate die Schwelle `τ_high` aus [R3] §D erreicht. Ist eine weiche Vorbedingung nicht erfüllt, **MUSS [MUST]** die Methode fortfahren, und jeder Eintrag, dessen Klassifikation von der nicht erfüllten Vorbedingung abhängt, **MUSS [MUST]** `proposed` bleiben, bis ein Operator ihn entscheidet. Für (b) sind das die Einträge, deren Zwecktest nur auf `assumed`-Anforderungen oder auf ein Artefakt unterhalb der Schwelle zurückführt
- P4. Die Methode **MUSS [MUST]** alle Vorbedingungen vor dem ersten Test prüfen und **MUSS [MUST]** für jede festhalten, ob sie erfüllt war

### A. Einheit und Quellen

- A1. Die Methode **MUSS [MUST]** **fachliche Capabilities** klassifizieren, wie [R1] §„Das Capability-Inventar" sie definiert: nutzer-bedeutsame Funktionen, die eine benannte Zielgruppe erkennt, jede auf eine Anforderung rückverfolgbar. Sie **DARF NICHT [MUST NOT]** Code-Artefakte (Module, Klassen, Endpunkte) klassifizieren
- A2. Wenn bereits ein Capability-Inventar existiert (`project/maturity/<slug>.md`), **MUSS [MUST]** die Methode dessen Capabilities und Identifier wiederverwenden. Wenn keines existiert, **MUSS [MUST]** die Methode die Capabilities top-down nach den Regeln von [R1] inventarisieren und Identifier im selben `C<n>`-Schema vergeben, sodass eine spätere Reifegrad-Bewertung sie unverändert übernimmt
- A3. Die Methode **MUSS [MUST]**, soweit vorhanden, Mission und Ziele [R4], die Anforderungs-Artefakte unter `project/requirements/` [R3] und das Zielgruppen-Artefakt [R2] lesen und **MUSS [MUST]** im Ergebnis benennen, welche davon sie konsumiert hat
- A4. Fehlt eine Quelle, **MUSS [MUST]** die Methode warnen, **SOLLTE [SHOULD]** die Fähigkeit empfehlen, die sie erzeugt, und **MUSS [MUST]** festhalten, welche Ersatzgrundlage die Klassifikation stattdessen verwendet hat. Über die harte Vorbedingung P1 hinaus ist eine fehlende Quelle ein **Soft Gate**: Sie blockiert den Lauf nicht
- A5. Nutzungshäufigkeit, Codeumfang und Implementierungsaufwand **DÜRFEN NICHT [MUST NOT]** als Identifikationskriterien verwendet werden. Sie **KÖNNEN [MAY]** als Kontext festgehalten werden

### B. Die Identifikationstests

- B1. Jede Capability **MUSS [MUST]** diesen drei Tests unterzogen werden, und jede Antwort **MUSS [MUST]** mit einer Ein-Satz-Begründung festgehalten werden:
  - **Zwecktest**: Führt die Capability direkt auf eine Aussage in der Mission, einem Ziel oder einer Anforderung zurück, die beschreibt, wofür die Anwendung da ist?
  - **Wegfalltest**: Wäre die Capability nicht verfügbar, könnte dann mindestens eine primäre Zielgruppe das Ergebnis nicht mehr erreichen, für das sie die Anwendung nutzt?
  - **Zielgruppentest**: Dient die Capability mindestens einer Zielgruppe, die im Zielgruppen-Artefakt [R2] als `primary` eingestuft ist?
- B2. Der Wegfalltest **MUSS [MUST]** für das *Ergebnis* der Capability beantwortet werden, nicht für ihre aktuelle Implementierung: Ein verfügbarer Workaround außerhalb der Anwendung macht aus einem „Ja" kein „Nein"; er wird als Kontext für die spätere Kritikalitätsbewertung festgehalten
- B3. Fehlt das Zielgruppen-Artefakt oder trägt es keine Einstufung, **MUSS [MUST]** der Zielgruppentest als `not answerable` zusammen mit der verwendeten Ersatzgrundlage (A4) festgehalten werden, der Wegfalltest **MUSS [MUST]** gegen dieselbe Ersatzgrundlage beantwortet werden, und die Klassifikation **MUSS [MUST]** als `proposed` markiert bleiben, bis ein Operator sie entscheidet

### C. Klassifikation

- C1. Jede Capability **MUSS [MUST]** genau eine Klasse erhalten:
  - `core`: Alle drei Tests sind mit „Ja" beantwortet
  - `enabling`: Die Capability ist nicht `core`, aber mindestens eine `core`-Capability lässt sich ohne sie nicht nutzen
  - `supporting`: alles Übrige
- C2. Jede `enabling`-Capability **MUSS [MUST]** die `core`-Capabilities auflisten, die von ihr abhängen. Eine `enabling`-Capability, von der keine abhängt, ist ein Klassifikationsfehler
- C3. Die Methode **MUSS [MUST]** für jede `core`-Capability prüfen, ohne welche Capabilities sie nicht laufen kann, und diese als `enabling` klassifizieren, sofern sie nicht selbst `core` sind, sodass die Abhängigkeitshülle des Kernsatzes vollständig ist
- C4. Wenn mehr als die Hälfte der inventarisierten Capabilities als `core` endet, **SOLLTE [SHOULD]** die Methode den Wegfalltest für jede von ihnen gemeinsam mit dem Operator erneut anwenden, bevor das Ergebnis geschrieben wird. Der Anteil ist ein Anlass für einen zweiten Blick, keine Grenze
- C5. Jede `supporting`-Capability **MUSS [MUST]** mit dem nicht bestandenen Test aufgeführt bleiben, sodass ein Ausschluss ebenso auditierbar ist wie eine Aufnahme

### D. Menschliche Entscheidung

- D1. Klassifikation ist ein Urteil. Werkzeuge **KÖNNEN [MAY]** Antworten und Klassen vorschlagen; eine Klasse **DARF NICHT [MUST NOT]** ohne ausdrückliche Operator-Entscheidung als `confirmed` festgehalten werden
- D2. Jede Capability **MUSS [MUST]** den Status `confirmed` oder `proposed` tragen, analog zur Unterscheidung `confirmed` / `assumed` in [R3]
- D3. Ein Konsument des Artefakts **MUSS [MUST]** `proposed`-Einträge von `confirmed`-Einträgen unterscheiden können, ohne die Begründung zu lesen

### E. Das Ergebnis-Artefakt

- E1. Das Ergebnis **MUSS [MUST]** nach `project/core-functions/<slug>.md` geschrieben werden, pluralisiert wie `project/requirements/`, sodass mehrere Scopes nebeneinander bestehen
- E2. Der Kopf **MUSS [MUST]** den Scope, das Datum, das Ergebnis der Vorbedingungsprüfung (P4), die konsumierten Quellen (A3) und jede Ersatzgrundlage (A4) benennen
- E3. Jeder Capability-Eintrag **MUSS [MUST]** tragen: `id`, `name`, eine Ein-Satz-`description`, die bedienten `audiences`, die `class`, die drei Testantworten mit ihren Begründungen, die `traces` auf die Aussagen aus Mission, Ziel oder Anforderung, die den Zwecktest stützen, den `status` und bei `enabling`-Einträgen die `gates`-Liste
- E4. Das Artefakt **MUSS [MUST]** menschenlesbares Markdown sein, das zuerst die `core`-Capabilities aufführt, dann `enabling`, dann `supporting`
- E5. Jede in einem Eintrag genannte Zielgruppe **MUSS [MUST]** auf eine Zielgruppe im konsumierten Zielgruppen-Artefakt auflösen, und jeder Trace **MUSS [MUST]** auf eine existierende Aussage auflösen; ein Verweis, der ins Leere führt, ist ein Fehler. Wurde kein Zielgruppen-Artefakt konsumiert, nennt der Eintrag stattdessen die Zielgruppen der Ersatzgrundlage und markiert sie als nicht auflösbar
- E6. Ein Artefakt aus einem erneuten Lauf (§F) **MUSS [MUST]** zusätzlich die Liste der Änderungen mit ihren Gründen und die Liste der stillgelegten Identifier tragen

### F. Erneute Identifikation

- F1. Die Methode **MUSS [MUST]** gegen ein bestehendes Artefakt wiederholbar sein, und ein erneuter Lauf **MUSS [MUST]** berichten, welche Capabilities hinzugekommen, entfallen oder umklassifiziert sind, statt das vorherige Ergebnis still zu ersetzen
- F2. Eine Umklassifikation **MUSS [MUST]** den Grund festhalten: eine geänderte Quellaussage, eine geänderte Zielgruppen-Einstufung oder eine Operator-Entscheidung
- F3. Identifier **MÜSSEN [MUST]** über Läufe hinweg stabil bleiben; der Identifier einer entfallenen Capability **DARF NICHT [MUST NOT]** wiederverwendet werden

### G. Konsumenten

- G1. Die Kritikalitätsbewertung aus `spec/project/business-criticality-assessment/` **MUSS [MUST]** ihren Funktionssatz aus diesem Artefakt beziehen, statt einen eigenen abzuleiten, und **MUSS [MUST]** `proposed`-Einträge als unentschieden behandeln
- G2. Andere Fähigkeiten, etwa die risikobasierte Testauswahl gemäß `spec/project/test-cycle-case-determination/` [R5], **KÖNNEN [MAY]** die Klassifikation als Eingabe konsumieren. Diese Spec ändert keine von ihnen

### H. Portfolio-Scope und Vererbung

- H1. Diese Spec trägt `Portfolio-Scope: portfolio` und **MUSS [MUST]** gemäß `spec/project/portfolio-inherited-spec-layer/` [R9] by-reference vererbbar bleiben: Ein Consumer-Repository deklariert `inherits:` auf einem gepinnten Hub-`ref` und identifiziert die Kernfunktionen seiner eigenen Anwendung gegen diesen Vertrag, ohne den Spec-Text zu kopieren
- H2. Der normative Inhalt **MUSS [MUST]** anwendungsunabhängig bleiben: Er schreibt die Tests, die Klassen und den Artefakt-Vertrag vor, nie eine feste Liste von Capabilities oder Zielgruppen

## Akzeptanzkriterien

- [ ] `spec/project/core-function-identification/` existiert mit `en.md` (kanonisch) und `de.md` (Übersetzung), trägt `Portfolio-Scope: portfolio` und ist in `spec/README.md` aufgeführt
- [ ] Die Einheit ist die fachliche Capability aus [R1]; Code-Artefakte sind ausgeschlossen; ein bestehendes Inventar und seine Identifier werden wiederverwendet (A1, A2)
- [ ] Die drei Tests (Zweck, Wegfall, Zielgruppe) sind benannt, jede Antwort wird mit Begründung festgehalten, und Nutzungshäufigkeit, Codeumfang und Aufwand sind als Kriterien ausgeschlossen (A5, B1)
- [ ] Die drei Klassen `core`, `enabling`, `supporting` sind mit einer Entscheidungsregel definiert, `enabling`-Einträge listen auf, was von ihnen abhängt, und `supporting`-Einträge bleiben mit dem nicht bestandenen Test aufgeführt (C1, C2, C5)
- [ ] Ohne jede Zweckquelle stoppt die Methode und schreibt kein Artefakt, und ein aus Code oder Gespräch abgeleiteter Zweck zählt nicht (P1, P2)
- [ ] Eine nicht erfüllte weiche Vorbedingung lässt den Lauf weiterlaufen, belässt die abhängigen Einträge bei `proposed`, und das Prüfergebnis wird je Vorbedingung festgehalten (P3, P4)
- [ ] Über P1 hinaus warnt eine fehlende Quelle und hält eine Ersatzgrundlage fest, ohne zu blockieren; ein nicht beantwortbarer Zielgruppentest belässt den Eintrag bei `proposed` (A4, B3)
- [ ] Keine Klasse ist ohne Operator-Entscheidung `confirmed`, und `proposed` ist von `confirmed` unterscheidbar (D1–D3)
- [ ] Artefaktpfad, Kopf und die Felder je Eintrag sind spezifiziert, und nicht auflösbare Zielgruppen- oder Trace-Verweise gelten als Fehler, und das Artefakt eines erneuten Laufs trägt seine Änderungen und stillgelegten Identifier (E1–E6)
- [ ] Ein erneuter Lauf berichtet Zugänge, Wegfälle und Umklassifikationen mit Gründen, und Identifier bleiben stabil (F1–F3)
- [ ] Kritikalitätseinstufung, Priorisierung, Reifegrad-Benotung und Gating sind als außerhalb des Scopes benannt
- [ ] Die Spec ist anwendungsunabhängig und gemäß [R9] by-reference vererbbar (H1, H2)
- [ ] EN- und DE-Version sind strukturell identisch (gleiche Überschriften, gleiche Anzahl an Anforderungen und Akzeptanzkriterien)

## Quellen

- Quellen abgerufen am 2026-12-10.
- [R1] `spec/project/capability-maturity-assessment/`: verantwortet die Capability-Einheit und die Top-down-Inventarregeln
- [R2] `spec/project/audience-identification/`: erzeugt die Zielgruppenliste und ihre Einstufung primary / secondary / peripheral
- [R3] `spec/project/requirements-elicitation/`: erzeugt `project/requirements/<slug>.md` und die Kennzeichnung `confirmed` / `assumed`
- [R4] `spec/project/mission/`: verantwortet `project/mission.md`; `project/goals.md` definiert die Schwester-Spec `spec/project/roadmap/`
- [R5] `spec/project/test-cycle-case-determination/`: verlangt risikobasierte Fallauswahl nach Wahrscheinlichkeit × Auswirkung
- [R9] `spec/project/portfolio-inherited-spec-layer/`: definiert, wie ein Consumer-Repository diese Spec by-reference erbt
- [R6] ITIL, Vital Business Function. Der offizielle ITIL-Text war nicht erreichbar; der Eintrag stützt sich auf eine gespiegelte Kopie des ITIL-V3-Glossars und einen Sekundärartikel
  - ITIL V3 Glossary, gespiegelt von der University of Utah; der Eintrag zur Business-Impact-Analyse beschreibt die Analyse als Identifikation der Vital Business Functions und ihrer Abhängigkeiten (Secondary): <https://it.utah.edu/_resources/documents/itil/ITILV3_Glossary.pdf>
  - `Advisera`, „Vital Business Function according to ITIL principles", zitiert die Definition und merkt an, dass sie „critical" undefiniert lässt (Secondary): <https://advisera.com/20000academy/?p=4476>
- [R7] Google SRE, Critical User Journey
  - Google SRE, „Product-Focused Reliability for SRE", modelliert eine Journey als Nutzerziel mit einer Menge von Aufgaben oder Schritten (Primary): <https://sre.google/resources/practices-and-processes/product-focused-reliability-for-sre/>
  - Google Cloud Blog, „A practical guide to setting SLOs", beschreibt eine Critical User Journey als Menge von Interaktionen eines Nutzers mit einem Dienst, um ein Ergebnis zu erreichen (Primary): <https://cloud.google.com/blog/products/management-tools/practical-guide-to-setting-slos>
- [R8] ISO/TS 22317:2021, Leitlinien für die Business-Impact-Analyse. Der normative Text liegt hinter einer Bezahlschranke; der Eintrag stützt sich auf die Katalogseite der ISO und das veröffentlichte Inhaltsverzeichnis, dessen Abschnitt 5.5 „Determine the prioritized activities" lautet
  - ISO-Katalogeintrag (Primary): <https://www.iso.org/standard/79000.html>
  - ANSI-Vorschau auf ISO/TS 22317:2021 mit Inhaltsverzeichnis (Primary): <https://webstore.ansi.org/preview-pages/ISO/preview_ISO+TS+22317-2021.pdf>

## Offene Fragen

- **Scanner.** Der interaktive Teil ist entschieden: Das Skill `core-function-identify` in `nolte-engineering` (bei seinen Konsumenten) verantwortet die Tests, die Operator-Bestätigung und das Schreiben und liest die Planungsartefakte selbst. Ob es einen read-only Scanner für die nutzerseitige Oberfläche der Anwendung braucht, bleibt offen, bis das Skill auf reale Anwendungen angewendet wurde
- **Gemeinsames Inventar.** A2 erlaubt, dass sowohl diese Methode als auch die Reifegrad-Bewertung das Capability-Inventar anlegen. Ob das Inventar ein eigenes Artefakt werden soll, das beide konsumieren, ist offen; [R1] führt dieselbe Frage
- **Granularität.** Wie grob eine Capability geschnitten ist („Auftragsverwaltung" gegenüber „einen Auftrag stornieren"), verändert, was den Wegfalltest besteht. [R1] überlässt die Granularität dem Projekt, und diese Spec erbt diese Lücke
- **Kernanteil-Anlass.** Der Anteil von einer Hälfte in C4 ist eine Ingenieursentscheidung ohne Literaturgrundlage; ob er projektkonfigurierbar sein soll, ist offen, bis die Methode auf reale Anwendungen angewendet wurde
