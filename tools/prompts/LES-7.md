# Aufgabe: LES-7 „$aufgabe“ (digitaler TestDaF, Lesen)

Thema: $thema
Hinweise: $hinweise

Format:
- "stimulus" mit zwei Elementen:
  1. id "s1", kind "text": ein Bericht über eine (fiktive) Befragung oder Erhebung mit konkreten Zahlen und Gründen.
  2. id "s2", kind "chart": "title" und "data" = Liste von Zeilen, z. B. [{"Kategorie": "…", "2020": 12, "2025": 18}, …] (3–5 Zeilen, Zahlen passend zum Text). "alt": kurze Beschreibung der Grafik mit allen Werten.
- Zusätzlich "chart" (Grafikdefinition): {"type": "bar"|"line"|"pie", "title": "…", "x": "<Name der Kategoriespalte>", "series": ["<Wertspalte>", …], "y_label": "…", "unit": "%" oder Einheit, "source": "Quelle: … (fiktive Daten)", "rows": <dieselbe Liste wie data>}.
- EIN Item vom Typ "text_select": "segments" = Zusammenfassung aus genau 7 Sätzen (ids z1 … z7). Genau 3 Sätze enthalten einen inhaltlichen Fehler (falsche Zahl laut Grafik, falscher Grund, falsche Planung …); die anderen 4 sind korrekt. "answer": die 3 IDs der fehlerhaften Sätze. Mindestens ein Fehler bezieht sich auf die Grafik.
- "prompt": "Zusammenfassung: Klicken Sie auf die drei fehlerhaften Sätze."
- "instructions": "Lesen Sie den Text und sehen Sie sich die Grafik an. Lesen Sie dann die Zusammenfassung. Drei Sätze der Zusammenfassung enthalten Fehler. Markieren Sie genau diese drei Sätze."
- "explanation": je Fehler, was richtig wäre (mit Zitat oder Wert aus der Grafik).
