# Aufgabe: LES-3 „$aufgabe“ (digitaler TestDaF, Lesen)

Thema: $thema
Hinweise: $hinweise

Format:
- Ein längerer populärwissenschaftlicher Artikel (Magazin-/Wissenschaftsjournalismus) mit 7–9 Absätzen als "stimulus" (id "s1", kind "text", "title", "body"; Absätze mit Leerzeile getrennt).
- Genau 7 Items vom Typ "single_choice" (ids i1 … i7), in der Reihenfolge des Textes. Jedes Item hat einen "prompt" (Frage oder Satzanfang) und genau 4 Optionen (ids a, b, c, d).
- Die Fragen prüfen Hauptaussagen, Details, Absichten der Forschenden und Schlussfolgerungen. Ablenker greifen Wörter aus dem Text auf, sind aber inhaltlich falsch oder stehen so nicht im Text.
- Richtige Optionen gleichmäßig über a–d verteilen.
- "instructions": "Lesen Sie den Text und die Aufgaben. Wählen Sie bei jeder Aufgabe die richtige Antwort. Die Aufgaben folgen der Reihenfolge des Textes."
- Jedes Item hat eine eigene "explanation" mit Zitat der Textstelle.
