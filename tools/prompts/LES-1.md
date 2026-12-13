# Aufgabe: LES-1 „$aufgabe“ (digitaler TestDaF, Lesen)

Thema: $thema
Hinweise: $hinweise

Format:
- Ein zusammenhängender Sachtext (Zeitungs- oder Ratgeberstil) mit genau 5 Lücken, verteilt über den ganzen Text, im Feld "text" EINES Items vom Typ "gap_select". Kein "stimulus".
- Lücken im Text als {{g1}} … {{g5}} markieren, in Lesereihenfolge. Absätze mit Leerzeile trennen.
- Jede Lücke hat genau 4 Optionen mit den IDs a, b, c, d (ein einzelnes Wort oder eine kurze Wortgruppe). Geprüft werden Wortschatz und Grammatik im Kontext: Verben mit Präfix, Präpositionen, Konnektoren, feste Verbindungen, Nomen. Nur eine Option passt grammatisch UND inhaltlich; die anderen sind ähnlich (gleiche Wortart, ähnliche Form oder Bedeutung).
- Die richtige Option steht nicht immer an derselben Position (a–d gemischt).
- "answer": {"g1": "<Options-ID>", …}.
- "instructions": "Lesen Sie den Text. Wählen Sie für jede Lücke das passende Wort. Klicken Sie dazu auf die Lücke und wählen Sie eine Antwort aus."
- "explanation": je Lücke kurz, warum die Lösung passt („1: … 2: …“).
