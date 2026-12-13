"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import {
  levelFromSamples,
  micErrorKind,
  pickMimeType,
  type MicErrorKind,
} from "@/lib/recorder-core";

export type Recording = {
  blob: Blob;
  url: string;
  mime: string;
  durationMs: number;
};

export type RecorderStatus =
  "idle" | "requesting" | "ready" | "recording" | "recorded" | "error";

/**
 * Mikrofon + MediaRecorder (P05-T02). Mikrofon bir kez açılır ve bileşen kaldırılana kadar
 * (veya `release`) açık kalır; seviye göstergesi akış açıkken çalışır. `maxSeconds` dolunca kayıt
 * kendiliğinden durur.
 */
export function useRecorder({
  maxSeconds,
  onRecorded,
}: {
  maxSeconds: number;
  onRecorded?: (rec: Recording) => void;
}) {
  const [status, setStatus] = useState<RecorderStatus>("idle");
  const [error, setError] = useState<MicErrorKind | null>(null);
  const [level, setLevel] = useState(0);
  const [elapsed, setElapsed] = useState(0);
  const [recording, setRecording] = useState<Recording | null>(null);

  const stream = useRef<MediaStream | null>(null);
  const recorder = useRef<MediaRecorder | null>(null);
  const audioCtx = useRef<AudioContext | null>(null);
  const raf = useRef<number | null>(null);
  const startedAt = useRef(0);
  const urlRef = useRef<string | null>(null);
  const onRecordedRef = useRef(onRecorded);
  useEffect(() => {
    onRecordedRef.current = onRecorded;
  }, [onRecorded]);

  const meter = useCallback(
    (s: MediaStream) => {
      const Ctx =
        window.AudioContext ??
        (window as unknown as { webkitAudioContext?: typeof AudioContext })
          .webkitAudioContext;
      if (!Ctx) return;
      const ctx = new Ctx();
      audioCtx.current = ctx;
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 1024;
      ctx.createMediaStreamSource(s).connect(analyser);
      const data = new Uint8Array(analyser.fftSize);
      const tick = () => {
        analyser.getByteTimeDomainData(data);
        setLevel(levelFromSamples(data));
        const rec = recorder.current;
        if (rec && rec.state === "recording") {
          const secs = (performance.now() - startedAt.current) / 1000;
          setElapsed(secs);
          if (secs >= maxSeconds) rec.stop();
        }
        raf.current = requestAnimationFrame(tick);
      };
      tick();
    },
    [maxSeconds],
  );

  const release = useCallback(() => {
    if (raf.current != null) cancelAnimationFrame(raf.current);
    raf.current = null;
    if (recorder.current?.state === "recording") recorder.current.stop();
    stream.current?.getTracks().forEach((t) => t.stop());
    stream.current = null;
    void audioCtx.current?.close().catch(() => {});
    audioCtx.current = null;
    setLevel(0);
  }, []);

  /** Mikrofonu açar (izin ister). Başarılıysa durum "ready". */
  const requestMic = useCallback(async (): Promise<boolean> => {
    if (stream.current) return true;
    if (
      typeof navigator === "undefined" ||
      !navigator.mediaDevices?.getUserMedia
    ) {
      setError(window.isSecureContext === false ? "insecure" : "unsupported");
      setStatus("error");
      return false;
    }
    if (typeof MediaRecorder === "undefined") {
      setError("unsupported");
      setStatus("error");
      return false;
    }
    setStatus("requesting");
    try {
      const s = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        },
      });
      stream.current = s;
      meter(s);
      setError(null);
      setStatus("ready");
      return true;
    } catch (e) {
      setError(micErrorKind(e));
      setStatus("error");
      return false;
    }
  }, [meter]);

  const start = useCallback(async () => {
    if (!(await requestMic()) || !stream.current) return;
    const mime = pickMimeType((t) => MediaRecorder.isTypeSupported(t));
    let rec: MediaRecorder;
    try {
      rec = new MediaRecorder(
        stream.current,
        mime ? { mimeType: mime } : undefined,
      );
    } catch (e) {
      setError(micErrorKind(e));
      setStatus("error");
      return;
    }
    const chunks: Blob[] = [];
    rec.ondataavailable = (ev) => {
      if (ev.data.size > 0) chunks.push(ev.data);
    };
    rec.onstop = () => {
      const durationMs = Math.min(
        maxSeconds * 1000,
        performance.now() - startedAt.current,
      );
      const type = rec.mimeType || mime || "audio/webm";
      const blob = new Blob(chunks, { type });
      if (urlRef.current) URL.revokeObjectURL(urlRef.current);
      const url = URL.createObjectURL(blob);
      urlRef.current = url;
      const result = { blob, url, mime: type, durationMs };
      setRecording(result);
      setElapsed(durationMs / 1000);
      setStatus("recorded");
      onRecordedRef.current?.(result);
    };
    recorder.current = rec;
    startedAt.current = performance.now();
    setElapsed(0);
    rec.start(1000);
    setStatus("recording");
  }, [maxSeconds, requestMic]);

  const stop = useCallback(() => {
    if (recorder.current?.state === "recording") recorder.current.stop();
  }, []);

  /** Kaydı atar (Neu aufnehmen); mikrofon açık kalır. */
  const reset = useCallback(() => {
    if (urlRef.current) URL.revokeObjectURL(urlRef.current);
    urlRef.current = null;
    setRecording(null);
    setElapsed(0);
    setStatus(stream.current ? "ready" : "idle");
  }, []);

  useEffect(
    () => () => {
      release();
      if (urlRef.current) URL.revokeObjectURL(urlRef.current);
    },
    [release],
  );

  return {
    status,
    error,
    level,
    elapsed,
    recording,
    requestMic,
    start,
    stop,
    reset,
    release,
  };
}
