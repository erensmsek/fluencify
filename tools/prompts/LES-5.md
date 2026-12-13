# Aufgabe: LES-5 „$aufgabe“ (digitaler TestDaF, Lesen)

Thema: $thema
Hinweise: $hinweise

Format:
- Ein vergleichender Informationstext über ZWEI Dinge (z. B. zwei Modelle, Verfahren, Programme) als "stimulus" (id "s1", kind "text", "title", "body").
- EIN Item vom Typ "category":
  - "categories": genau 4, ids und Texte: die zwei Dinge (sprechende IDs), "beide" („beide“) und "keines" („keines“ bzw. passend „keins der beiden“).
  - "statements": genau 7 Aussagen (ids a1 … a7), umformuliert (nicht wörtlich aus dem Text). Jede Kategorie kommt mindestens einmal als Lösung vor, „keines“ höchstens zweimal.
  - "answer": {"a1": "<Kategorie-ID>", …}.
- "prompt": "Worauf bezieht sich die Aussage?"
- "instructions": "Lesen Sie den Text. Auf wen oder was bezieht sich die Aussage: auf <A>, auf <B>, auf beide oder auf keines? Wählen Sie für jede Aussage eine Kategorie." (<A>/<B> durch die Namen ersetzen.)
