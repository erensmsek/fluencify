"use client";

// Canlı quiz istemcisi (P12-T03/T04). Protokol: api/app/quiz/live_router.py ve P12 Devir notları.
import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from "react";

import { type Basis, oeffentlicheBasis } from "./adresse";

export type LiveState = "lobby" | "question" | "reveal" | "leaderboard" | "podium";

export type LiveOption = { id: string; text: string };

export type LiveQuestion = {
  index: number;
  total: number;
  prompt: string;
  options: LiveOption[];
  seconds: number;
  remaining_ms: number;
  answer?: string;
};

export type BoardRow = { rank: number; nickname: string; score: number; correct: number };

export type HostView = {
  type: "state";
  role: "host";
  pin: string;
  quiz_id: string;
  title: string;
  state: LiveState;
  players: { nickname: string; connected: boolean }[];
  question: LiveQuestion | null;
  answered: number;
  distribution: Record<string, number> | null;
  leaderboard: BoardRow[] | null;
  podium: BoardRow[] | null;
};

export type PlayerView = {
  type: "state";
  role: "player";
  title: string;
  state: LiveState;
  nickname: string;
  score: number;
  rank: number;
  players: number;
  question: LiveQuestion | null;
  answered: boolean;
  my_option: string | null;
  correct: boolean | null;
  points: number | null;
  podium: BoardRow[] | null;
};

export type ServerMessage =
  | HostView
  | PlayerView
  | { type: "joined"; token: string; nickname: string }
  | { type: "error"; code: string; message: string }
  | { type: "ended" };

/** Sunucunun bilinçli kapatma kodları: bunlarda yeniden bağlanılmaz. */
export const CLOSE = { UNAUTHORIZED: 4401, FORBIDDEN: 4403, NOT_FOUND: 4404, ENDED: 4410 } as const;

export type SocketStatus = "connecting" | "open" | "reconnecting" | "closed";

/**
 * Yeniden bağlanan WebSocket. `path` null ise bağlanmaz. 4000+ kodlarda (yetki, PIN yok, bitti)
 * durur ve `closeCode` verir; diğer kopmalarda artan beklemeyle yeniden dener.
 */
export function useLiveSocket(
  path: string | null,
  handlers: { onOpen?: (send: (msg: object) => void) => void; onMessage: (msg: ServerMessage) => void },
) {
  const [status, setStatus] = useState<SocketStatus>("connecting");
  const [closeCode, setCloseCode] = useState<number | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const handlersRef = useRef(handlers);
  useEffect(() => {
    handlersRef.current = handlers;
  });

  const send = useCallback((msg: object) => {
    const ws = wsRef.current;
    if (ws?.readyState === WebSocket.OPEN) ws.send(JSON.stringify(msg));
  }, []);

  useEffect(() => {
    if (!path) return;
    let stopped = false;
    let tries = 0;
    let timer: ReturnType<typeof setTimeout> | undefined;

    const connect = () => {
      const proto = window.location.protocol === "https:" ? "wss" : "ws";
      const ws = new WebSocket(`${proto}://${window.location.host}${path}`);
      wsRef.current = ws;
      ws.onopen = () => {
        tries = 0;
        setStatus("open");
        handlersRef.current.onOpen?.(send);
      };
      ws.onmessage = (e) => {
        try {
          handlersRef.current.onMessage(JSON.parse(e.data) as ServerMessage);
        } catch {
          // bozuk mesaj: yok say
        }
      };
      ws.onclose = (e) => {
        if (stopped || wsRef.current !== ws) return;
        if (e.code >= 4000) {
          setCloseCode(e.code);
          setStatus("closed");
          return;
        }
        tries += 1;
        setStatus("reconnecting");
        timer = setTimeout(connect, Math.min(5000, 500 * tries));
      };
    };

    // Telefon ekranı kilitlenince veya ağ değişince bağlantı sessizce ölebilir (açık görünür ama
    // mesaj gelmez). Sayfa ≥ 3 sn gizli kaldıktan sonra görünür olunca veya ağ geri gelince
    // hemen temiz bir bağlantı kurulur; token ile aynı oyuncu olarak dönülür.
    let hiddenAt: number | null = null;
    const reconnectNow = () => {
      if (stopped) return;
      clearTimeout(timer);
      const old = wsRef.current;
      wsRef.current = null;
      old?.close();
      setStatus("reconnecting");
      connect();
    };
    const onVisibility = () => {
      if (document.visibilityState === "hidden") {
        hiddenAt = Date.now();
      } else if (hiddenAt != null) {
        const away = Date.now() - hiddenAt;
        hiddenAt = null;
        if (away >= 3000) reconnectNow();
      }
    };
    document.addEventListener("visibilitychange", onVisibility);
    window.addEventListener("online", reconnectNow);

    connect();
    return () => {
      stopped = true;
      clearTimeout(timer);
      document.removeEventListener("visibilitychange", onVisibility);
      window.removeEventListener("online", reconnectNow);
      wsRef.current?.close();
      wsRef.current = null;
    };
  }, [path, send]);

  return { status, closeCode, send };
}

/** Sorunun bitiş anı: mesaj geldiği andaki kalan süreden hesaplanır (saat farkı önemsiz). */
export function deadlineOf(q: LiveQuestion | null): number | null {
  return q ? Date.now() + q.remaining_ms : null;
}

/** Geri sayım: kalan saniye (yukarı yuvarlanmış), 250 ms'de bir güncellenir. */
export function useSecondsLeft(deadline: number | null): number | null {
  const [now, setNow] = useState<number | null>(null);
  useEffect(() => {
    if (deadline == null) return;
    const tick = () => setNow(Date.now());
    const first = setTimeout(tick, 0);
    const id = setInterval(tick, 250);
    return () => {
      clearTimeout(first);
      clearInterval(id);
    };
  }, [deadline]);
  if (deadline == null || now == null) return null;
  return Math.max(0, Math.ceil((deadline - now) / 1000));
}

/** Cevap seçenekleri için sabit renk + harf (renk körlüğü için harf de var). */
export const OPTION_STYLES = [
  { letter: "A", className: "bg-lesen text-white" },
  { letter: "B", className: "bg-hoeren text-white" },
  { letter: "C", className: "bg-schreiben text-white" },
  { letter: "D", className: "bg-sprechen text-white" },
  { letter: "E", className: "bg-nacht-800 text-white" },
  { letter: "F", className: "bg-primary text-primary-foreground" },
] as const;

export function optionStyle(i: number) {
  return OPTION_STYLES[i % OPTION_STYLES.length];
}

const keinAbo = () => () => {};

/**
 * Telefonların açacağı temel adres (QR, davet linkleri). NEXT_PUBLIC_QUIZ_BASE_URL varsa o,
 * yoksa sayfanın adresi; ikincisi localhost ise `nurLokal` true (arayüz uyarır). Sunucuda null.
 */
export function useOeffentlicheBasis(): Basis | null {
  const origin = useSyncExternalStore(keinAbo, () => window.location.origin, () => "");
  return origin ? oeffentlicheBasis(process.env.NEXT_PUBLIC_QUIZ_BASE_URL, origin) : null;
}
