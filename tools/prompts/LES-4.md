# Aufgabe: LES-4 „$aufgabe“ (digitaler TestDaF, Lesen)

Thema: $thema
Hinweise: $hinweise

Format:
- Ein meinungsbetonter Text (Forumsbeitrag, Kommentar oder Leserbrief einer Studentin / eines Studenten) als "stimulus" (id "s1", kind "text", "title", "body").
- EIN Item vom Typ "match":
  - "targets": genau 4 markierte Textabschnitte (ids t1 … t4, in Textreihenfolge). Der "text" jedes Targets ist ein WÖRTLICHES Zitat aus dem body (Teilsatz oder Satz, Zeichen für Zeichen identisch, ohne Anführungszeichen).
  - "options": genau 8 Sprachhandlungen (sprechende IDs, z. B. "einraeumen", "vorschlag"), formuliert als Infinitivgruppe: „einen Gegenstandpunkt teilweise anerkennen“, „eine Behauptung mit Zahlen widerlegen“, „einen Lösungsvorschlag machen“, „ein Beispiel aus dem eigenen Alltag anführen“, „eine Befürchtung äußern“, „eine Forderung stellen“, „die eigene Position begründen“ …
  - 4 Optionen passen, 4 nicht. Die nicht passenden müssen zu KEINEM der Targets passen.
  - "answer": {"t1": "<Options-ID>", …}; jede Option höchstens einmal.
- "prompt": "Welche Sprachhandlung passt zu den markierten Abschnitten?"
- "instructions": "Lesen Sie den Text. Im Text sind vier Abschnitte markiert. Was macht die Autorin oder der Autor in diesen Abschnitten? Wählen Sie für jeden Abschnitt die passende Sprachhandlung. Vier Sprachhandlungen passen nicht."
