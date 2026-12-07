"use client";

import {
  DndContext,
  KeyboardSensor,
  PointerSensor,
  closestCenter,
  useSensor,
  useSensors,
  type DragEndEvent,
} from "@dnd-kit/core";
import {
  SortableContext,
  arrayMove,
  sortableKeyboardCoordinates,
  useSortable,
  verticalListSortingStrategy,
} from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";
import { cn } from "cn";
import { ArrowDown, ArrowUp, Check, GripVertical, X } from "lucide-react";
import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";
import type { Option, OrderItem } from "@/lib/tasks";

import { asList, type ItemProps } from "./types";

/** Sıralama: sürükle-bırak, sürükleme tutamacında boşluk + ok tuşları veya yukarı/aşağı düğmeleri. */
export function Order({ item, value, onChange, disabled, result }: ItemProps<OrderItem, string[]>) {
  const t = useTranslations("items");
  const order = value ?? item.parts.map((p) => p.id);
  const byId = new Map(item.parts.map((p) => [p.id, p]));
  const solution = asList(result?.solution);
  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 4 } }),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  );

  const pos = (id: string | number) => order.indexOf(String(id)) + 1;

  function move(from: number, to: number) {
    if (to < 0 || to >= order.length) return;
    onChange(arrayMove(order, from, to));
  }

  function onDragEnd({ active, over }: DragEndEvent) {
    if (!over || active.id === over.id) return;
    move(order.indexOf(String(active.id)), order.indexOf(String(over.id)));
  }

  // Puan geçiş başına verilir (02 §5): i. parçadan sonra doğru parça mı geliyor?
  // Sonuç, satırlar boyanarak değil iki satırın ARASINDAKİ işaretle gösterilir; böylece
  // doğru yerdeki bir parça, sonraki geçiş yanlış diye kırmızı görünmez.
  const nextOk = (i: number) => {
    const s = solution.indexOf(order[i]);
    return s >= 0 && solution[s + 1] === order[i + 1];
  };

  return (
    <div className="flex flex-col gap-3">
      {item.prompt && <p className="font-medium">{item.prompt}</p>}
      <DndContext
        sensors={sensors}
        collisionDetection={closestCenter}
        onDragEnd={onDragEnd}
        accessibility={{
          screenReaderInstructions: { draggable: t("ziehenHinweis") },
          announcements: {
            onDragStart: ({ active }) => t("dnd.aufgenommen", { n: pos(active.id) }),
            onDragOver: ({ over }) => (over ? t("dnd.ueber", { n: pos(over.id) }) : undefined),
            onDragEnd: ({ over }) => (over ? t("dnd.abgelegt", { n: pos(over.id) }) : undefined),
            onDragCancel: () => t("dnd.abgebrochen"),
          },
        }}
      >
        <SortableContext items={order} strategy={verticalListSortingStrategy}>
          <ol className={cn("flex flex-col", result ? "gap-4" : "gap-2")}>
            {order.map((id, i) => {
              const part = byId.get(id);
              if (!part) return null;
              const last = i === order.length - 1;
              return (
                <SortableRow
                  key={id}
                  part={part}
                  index={i}
                  last={last}
                  disabled={disabled}
                  onMove={move}
                  transitionOk={result && !last ? nextOk(i) : undefined}
                />
              );
            })}
          </ol>
        </SortableContext>
      </DndContext>
      {result && !result.is_correct && solution.length > 0 && (
        <div className="rounded-lg bg-muted p-3 text-sm">
          <p className="mb-1 font-medium">{t("richtigeReihenfolge")}</p>
          <ol className="list-decimal pl-5">
            {solution.map((id) => (
              <li key={id} className="whitespace-pre-line">
                {byId.get(id)?.text}
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
}

function SortableRow({
  part,
  index,
  last,
  disabled,
  onMove,
  transitionOk,
}: {
  part: Option;
  index: number;
  last: boolean;
  disabled?: boolean;
  onMove: (from: number, to: number) => void;
  /** Sonuç modunda: bu satırla bir sonraki arasındaki geçiş doğru mu? */
  transitionOk?: boolean;
}) {
  const t = useTranslations("items");
  const { attributes, listeners, setNodeRef, setActivatorNodeRef, transform, transition, isDragging } =
    useSortable({ id: part.id, disabled });

  return (
    <li
      ref={setNodeRef}
      style={{ transform: CSS.Transform.toString(transform), transition }}
      className={cn(
        "relative flex items-center gap-2 rounded-lg border bg-background p-2",
        isDragging && "z-10 shadow-lg",
      )}
    >
      {transitionOk !== undefined && (
        <span
          className={cn(
            "absolute -bottom-3.5 left-1/2 z-10 flex size-6 -translate-x-1/2 items-center justify-center rounded-full border-2 bg-background",
            transitionOk
              ? "border-emerald-600 text-emerald-700 dark:text-emerald-400"
              : "border-red-600 text-red-700 dark:text-red-400",
          )}
        >
          {transitionOk ? <Check className="size-3.5" /> : <X className="size-3.5" />}
          <span className="sr-only">
            {t(transitionOk ? "uebergangRichtig" : "uebergangFalsch", { a: index + 1, b: index + 2 })}
          </span>
        </span>
      )}
      <button
        type="button"
        ref={setActivatorNodeRef}
        {...attributes}
        {...listeners}
        disabled={disabled}
        aria-label={t("verschieben", { n: index + 1 })}
        className="cursor-grab touch-none rounded p-1 text-muted-foreground outline-none focus-visible:ring-3 focus-visible:ring-ring/50 disabled:cursor-default"
      >
        <GripVertical className="size-4" />
      </button>
      <span className="w-5 shrink-0 text-sm font-semibold text-muted-foreground">{index + 1}</span>
      <span className="flex-1 whitespace-pre-line">{part.text}</span>
      {!disabled && (
        <span className="flex shrink-0 flex-col gap-0.5 sm:flex-row">
          <Button
            type="button"
            variant="ghost"
            size="icon-sm"
            aria-label={t("nachOben")}
            disabled={index === 0}
            onClick={() => onMove(index, index - 1)}
          >
            <ArrowUp />
          </Button>
          <Button
            type="button"
            variant="ghost"
            size="icon-sm"
            aria-label={t("nachUnten")}
            disabled={last}
            onClick={() => onMove(index, index + 1)}
          >
            <ArrowDown />
          </Button>
        </span>
      )}
    </li>
  );
}
