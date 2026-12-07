"use client";

import type { Item, ItemResult } from "@/lib/tasks";

import { Category } from "./category";
import { GapSelect } from "./gap-select";
import { Match } from "./match";
import { OpenText } from "./open-text";
import { Order } from "./order";
import { ShortAnswer } from "./short-answer";
import { SingleChoice } from "./single-choice";
import { Speech } from "./speech";
import { TextSelect } from "./text-select";

type Props = {
  item: Item;
  value: unknown;
  onChange: (value: unknown) => void;
  disabled?: boolean;
  result?: ItemResult;
};

/** Item tipine göre doğru bileşeni seçer. */
export function ItemView({ item, value, onChange, disabled, result }: Props) {
  const common = { onChange, disabled, result };
  switch (item.type) {
    case "single_choice":
      return <SingleChoice item={item} value={value as string} {...common} />;
    case "gap_select":
      return <GapSelect item={item} value={value as Record<string, string>} {...common} />;
    case "order":
      return <Order item={item} value={value as string[]} {...common} />;
    case "match":
      return <Match item={item} value={value as Record<string, string>} {...common} />;
    case "category":
      return <Category item={item} value={value as Record<string, string>} {...common} />;
    case "text_select":
      return <TextSelect item={item} value={value as string[]} {...common} />;
    case "short_answer":
      return <ShortAnswer item={item} value={value as string} {...common} />;
    case "open_text":
      return <OpenText item={item} value={value as string} {...common} />;
    case "speech":
      return <Speech item={item} value={undefined} {...common} />;
  }
}

/** Gönderilecek başlangıç değeri. Sıralamada ekranda görünen sıra zaten bir cevaptır. */
export function initialValue(item: Item): unknown {
  return item.type === "order" ? item.parts.map((p) => p.id) : undefined;
}

/** Öğrenci bu item'a bir şey girdi mi? (Abgeben öncesi uyarı için) */
export function isAnswered(item: Item, value: unknown): boolean {
  switch (item.type) {
    case "order":
    case "speech":
      return true;
    case "gap_select":
      return item.gaps.every((g) => (value as Record<string, string> | undefined)?.[g.id]);
    case "match":
      return item.targets.every((t) => (value as Record<string, string> | undefined)?.[t.id]);
    case "category":
      return item.statements.every((s) => (value as Record<string, string> | undefined)?.[s.id]);
    case "text_select":
      return Array.isArray(value) && value.length > 0;
    default:
      return typeof value === "string" && value.trim().length > 0;
  }
}
