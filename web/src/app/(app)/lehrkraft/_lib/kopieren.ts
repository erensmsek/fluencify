// Panoya kopyalama, yedek yollarıyla. Saf mantık: tarayıcı nesneleri parametre, testte sahtesi verilir.
//
// navigator.clipboard yalnızca güvenli bağlamda (HTTPS veya localhost) vardır; okulda
// http://192.168.x.x:3000 ile açılınca yoktur. O zaman gizli bir textarea + execCommand("copy")
// denenir. O da olmazsa "fehler" döner ve arayüz linki seçili gösterip elle kopyalamayı söyler.
// Hata asla sessizce yutulmaz.

export type KopierErgebnis = "clipboard" | "execCommand" | "fehler";

type Pano = { writeText(text: string): Promise<void> };

type Dokument = {
  createElement(tag: "textarea"): HTMLTextAreaElement;
  body: { appendChild(el: unknown): unknown; removeChild(el: unknown): unknown };
  execCommand(cmd: "copy"): boolean;
};

export async function kopieren(
  text: string,
  umgebung: { clipboard?: Pano | null; sicher?: boolean; dokument?: Dokument | null } = {},
): Promise<KopierErgebnis> {
  const { clipboard, sicher, dokument } = umgebung;
  if (clipboard && sicher !== false) {
    try {
      await clipboard.writeText(text);
      return "clipboard";
    } catch {
      // izin yok / odak yok → yedek yola geç
    }
  }
  if (dokument) {
    let feld: HTMLTextAreaElement | null = null;
    try {
      feld = dokument.createElement("textarea");
      feld.value = text;
      feld.setAttribute("readonly", "");
      feld.style.position = "fixed";
      feld.style.top = "0";
      feld.style.left = "-9999px";
      feld.style.opacity = "0";
      dokument.body.appendChild(feld);
      feld.select();
      feld.setSelectionRange(0, text.length);
      if (dokument.execCommand("copy")) return "execCommand";
    } catch {
      // execCommand desteklenmiyor
    } finally {
      if (feld) {
        try {
          dokument.body.removeChild(feld);
        } catch {
          // zaten kaldırılmış
        }
      }
    }
  }
  return "fehler";
}

/** Tarayıcıdaki gerçek nesnelerle kopyalar. */
export function imBrowserKopieren(text: string): Promise<KopierErgebnis> {
  return kopieren(text, {
    clipboard: typeof navigator !== "undefined" ? navigator.clipboard : null,
    sicher: typeof window !== "undefined" ? window.isSecureContext : false,
    dokument: typeof document !== "undefined" ? (document as unknown as Dokument) : null,
  });
}
