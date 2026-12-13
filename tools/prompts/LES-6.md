# Aufgabe: LES-6 „$aufgabe“ (digitaler TestDaF, Lesen)

Thema: $thema
Hinweise: $hinweise

Format:
- Ein argumentativer Sachtext, der ein Thema aus mehreren Perspektiven betrachtet, als "stimulus" (id "s1", kind "text", "title", "body").
- EIN Item vom Typ "match":
  - "options": genau 8 Begriffe aus 4 Begriffspaaren nach dem Muster „Vorteil/Nachteil“ oder „Chance/Risiko“ für 4 Gruppen oder Bereiche (z. B. „Chance für Studierende“, „Risiko für Studierende“, „Chance für Unternehmen“ …). Sprechende IDs ("chance_stud" …).
  - "targets": genau 4 Aussagen (ids t1 … t4), die den Inhalt des Textes UMFORMULIERT wiedergeben (nicht wörtlich).
  - Jede Aussage passt zu genau einem Begriff; 4 Begriffe bleiben übrig. "answer": {"t1": "<Options-ID>", …}, jede Option höchstens einmal.
- "prompt": "Welcher Begriff passt zu der Aussage?"
- "instructions": "Lesen Sie den Text. Ordnen Sie jeder Aussage den passenden Begriff zu. Vier Begriffe passen nicht."
