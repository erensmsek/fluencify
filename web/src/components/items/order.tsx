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
import { ArrowDown, ArrowUp, GripVertical } from "lucide-react";
import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";
import type { Option, OrderItem } from "@/lib/tasks";

import { asList, mark, type ItemProps } from "./types";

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

  // i. parçadan sonra doğru parça mı geliyor? (Puan bu geçişlere verilir, 02 §5.)
  const nextOk = (i: number) => {
    const s = solution.indexOf(order[i]);
    return s >= 0 && solution[s + 1] === order[i + 1];
  };
  // Sonuç rengi: parça doğru yerdeyse VEYA bir komşusuyla doğru ikili oluşturuyorsa yeşil.
  // (Yalnızca "sonraki geçiş"e bakmak, doğru yerdeki bir parçayı kırmızı gösteriyordu.)
  const rowOk = (i: number) =>
    solution[i] === order[i] || nextOk(i) || (i > 0 && nextOk(i - 1));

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
          <ol className="flex flex-col gap-2">
            {order.map((id, i) => {
              const part = byId.get(id);
              if (!part) return null;
              const state = result ? (rowOk(i) ? mark.correct : mark.wrong) : "";
              return (
                <SortableRow
                  key={id}
                  part={part}
                  index={i}
                  last={i === order.length - 1}
                  disabled={disabled}
                  className={state}
                  onMove={move}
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
  className,
  onMove,
}: {
  part: Option;
  index: number;
  last: boolean;
  disabled?: boolean;
  className?: string;
  onMove: (from: number, to: number) => void;
}) {
  const t = useTranslations("items");
  const { attributes, listeners, setNodeRef, setActivatorNodeRef, transform, transition, isDragging } =
    useSortable({ id: part.id, disabled });

  return (
    <li
      ref={setNodeRef}
      style={{ transform: CSS.Transform.toString(transform), transition }}
      className={cn(
        "flex items-center gap-2 rounded-lg border bg-background p-2",
        isDragging && "relative z-10 shadow-lg",
        className,
      )}
    >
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
