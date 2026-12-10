"use client";

import type { KeyboardEvent, RefObject } from "react";
import { useTranslations } from "next-intl";

import { Textarea } from "@/components/ui/textarea";
import { insertAt, umlautForKey } from "@/lib/writing-core";

type Props = {
  id: string;
  value: string;
  onChange: (value: string) => void;
  disabled?: boolean;
  textareaRef: RefObject<HTMLTextAreaElement | null>;
  describedBy?: string;
};

/**
 * Düz metin editörü (paragraflar boş satırla ayrılır). Tarayıcının yazım denetimi kapalıdır:
 * dijital TestDaF'ta da yoktur ve hataları LanguageTool/KI-Einschätzung gösterir.
 */
export function Editor({ id, value, onChange, disabled, textareaRef, describedBy }: Props) {
  const t = useTranslations("schreiben");

  function onKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    const char = umlautForKey(e);
    if (!char) return;
    e.preventDefault();
    insertIntoTextarea(textareaRef.current, char, onChange);
  }

  return (
    <Textarea
      id={id}
      ref={textareaRef}
      value={value}
      disabled={disabled}
      lang="de"
      spellCheck={false}
      autoComplete="off"
      autoCorrect="off"
      placeholder={t("platzhalter")}
      aria-describedby={describedBy}
      onChange={(e) => onChange(e.target.value)}
      onKeyDown={onKeyDown}
      className="min-h-[24rem] resize-y rounded-xl px-4 py-3.5 font-reading text-base leading-[1.65]"
    />
  );
}

/**
 * İmleç konumuna karakter ekler. Önce `execCommand("insertText")` denenir: geri alma (Strg+Z)
 * geçmişini korur ve normal bir `input` olayı üretir. Desteklenmezse değer elle güncellenir.
 */
export function insertIntoTextarea(
  el: HTMLTextAreaElement | null,
  char: string,
  onChange: (value: string) => void,
) {
  if (!el || el.disabled) return;
  el.focus();
  const before = el.value;
  let ok = false;
  try {
    ok = document.execCommand("insertText", false, char);
  } catch {
    ok = false;
  }
  if (ok && el.value !== before) return;
  const next = insertAt(before, el.selectionStart, el.selectionEnd, char);
  onChange(next.value);
  requestAnimationFrame(() => el.setSelectionRange(next.caret, next.caret));
}
