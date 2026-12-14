"""content/ klasöründeki YAML dosyalarını bulur, okur ve doğrular.

Hem doğrulama aracı (validate.py) hem de seed (seed.py) bu modülü kullanır,
böylece "doğrulamadan geçen içerik = yüklenen içerik" garanti olur.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from app.content.schema import ExamSet, StrategyCard, Task
from app.content.task_type_rules import check_task_rules

SKIP_DIRS = {
    "media",
    "demo",  # P07-T01: hazır demo cevapları (content/demo/answers.yaml), görev değil
    "rubrics",
    "lernpfad",
    "decks",
    "einstufung",
    "erklaerungen",  # P22
    "calibration",  # P04-T02: KI-Bewertung kalibrasyon metinleri, görev değil
}  # başka fazların dosyaları (einstufung: P18, erklaerungen: P22)


@dataclass
class Issue:
    file: str
    line: int | None
    message: str
    level: str = "error"  # error | warning

    def __str__(self) -> str:
        where = f"{self.file}:{self.line}" if self.line else self.file
        label = "HATA" if self.level == "error" else "UYARI"
        return f"{where}: {label}: {self.message}"


@dataclass
class ContentBundle:
    tasks: dict[str, Task] = field(default_factory=dict)
    exam_sets: dict[str, ExamSet] = field(default_factory=dict)
    strategies: dict[str, StrategyCard] = field(default_factory=dict)
    sources: dict[str, str] = field(default_factory=dict)  # id → dosya yolu
    examples: set[str] = field(default_factory=set)  # _examples altındaki görev id'leri
    issues: list[Issue] = field(default_factory=list)

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.level == "error"]

    @property
    def warnings(self) -> list[Issue]:
        return [i for i in self.issues if i.level == "warning"]


# --------------------------------------------------------------------------- YAML + satır numarası


def _line_for(node: yaml.Node | None, loc: tuple[Any, ...]) -> int | None:
    """Pydantic hata konumunu (loc) YAML dosyasındaki satıra çevirir."""
    if node is None:
        return None
    line = node.start_mark.line + 1
    for part in loc:
        if isinstance(node, yaml.MappingNode) and isinstance(part, str):
            nxt = next((v for k, v in node.value if getattr(k, "value", None) == part), None)
            if nxt is None:
                continue  # ör. discriminated union etiketi
            node = nxt
        elif isinstance(node, yaml.SequenceNode) and isinstance(part, int):
            if part >= len(node.value):
                break
            node = node.value[part]
        else:
            continue
        line = node.start_mark.line + 1
    return line


def _fmt_loc(loc: tuple[Any, ...]) -> str:
    out = ""
    for p in loc:
        if isinstance(p, int):
            out += f"[{p}]"
        elif p in {
            "single_choice",
            "gap_select",
            "order",
            "match",
            "category",
            "text_select",
            "short_answer",
            "open_text",
            "speech",
        }:
            continue  # union etiketi, kullanıcı için gürültü
        else:
            out += f".{p}" if out else str(p)
    return out


def _read_yaml(path: Path, rel: str, bundle: ContentBundle) -> tuple[Any, yaml.Node | None]:
    try:
        text = path.read_text(encoding="utf-8")
        return yaml.safe_load(text), yaml.compose(text)
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        bundle.issues.append(Issue(rel, mark.line + 1 if mark else None, f"YAML okunamadı: {exc}"))
    except OSError as exc:
        bundle.issues.append(Issue(rel, None, f"dosya okunamadı: {exc}"))
    return None, None


def _validate(model, data, rel: str, node, bundle: ContentBundle):
    try:
        return model.model_validate(data)
    except ValidationError as exc:
        for err in exc.errors():
            loc = tuple(err["loc"])
            msg = err["msg"].removeprefix("Value error, ")
            bundle.issues.append(
                Issue(rel, _line_for(node, loc), f"{_fmt_loc(loc) or '(kök)'}: {msg}")
            )
        return None


# --------------------------------------------------------------------------- yükleme


def _kind_for(rel_parts: tuple[str, ...]) -> str | None:
    if rel_parts[0] in SKIP_DIRS:
        return None
    if "exam_sets" in rel_parts:
        return "exam_set"
    if "strategies" in rel_parts:
        return "strategy"
    return "task"


def load_content(root: Path, include_examples: bool = True) -> ContentBundle:
    bundle = ContentBundle()
    if not root.is_dir():
        bundle.issues.append(Issue(str(root), None, "içerik klasörü bulunamadı"))
        return bundle

    for path in sorted(root.rglob("*.y*ml")):
        rel_path = path.relative_to(root)
        rel = str(rel_path)
        parts = rel_path.parts
        is_example = parts[0] == "_examples"
        if is_example and not include_examples:
            continue
        kind = _kind_for(parts[1:] if is_example else parts)
        if kind is None:
            continue

        data, node = _read_yaml(path, rel, bundle)
        if data is None:
            if node is None and not any(i.file == rel for i in bundle.issues):
                bundle.issues.append(Issue(rel, None, "dosya boş"))
            continue

        if kind == "task":
            _load_task(path, rel, data, node, bundle, root, is_example)
        elif kind == "exam_set":
            es = _validate(ExamSet, data, rel, node, bundle)
            if es:
                _register(bundle.exam_sets, es.id, es, rel, bundle, path)
        else:
            card = _validate(StrategyCard, data, rel, node, bundle)
            if card:
                if path.stem != card.id:
                    bundle.issues.append(Issue(rel, 1, f"dosya adı '{card.id}.yaml' olmalı"))
                _register(bundle.strategies, card.id, card, rel, bundle, path)

    _cross_checks(bundle)
    return bundle


def _register(store: dict, key: str, obj, rel: str, bundle: ContentBundle, path: Path) -> None:
    if key in store:
        bundle.issues.append(Issue(rel, 1, f"id '{key}' zaten kullanılıyor: {bundle.sources[key]}"))
        return
    store[key] = obj
    bundle.sources[key] = rel


def _load_task(
    path: Path, rel: str, data, node, bundle: ContentBundle, root: Path, is_example: bool
) -> None:
    task = _validate(Task, data, rel, node, bundle)
    if task is None:
        return
    if path.stem != task.id:
        bundle.issues.append(
            Issue(
                rel,
                _line_for(node, ("id",)),
                f"id '{task.id}' dosya adıyla ('{path.stem}') aynı olmalı",
            )
        )
        return

    errors, warnings = check_task_rules(task)
    for e in errors:
        bundle.issues.append(Issue(rel, _line_for(node, ("items",)), e))
    for w in warnings:
        bundle.issues.append(Issue(rel, None, w, level="warning"))

    for i, s in enumerate(task.stimulus):
        if s.src and not (root / "media" / s.src).is_file():
            bundle.issues.append(
                Issue(
                    rel,
                    _line_for(node, ("stimulus", i, "src")),
                    f"medya dosyası yok: media/{s.src}",
                )
            )

    if errors or any(i.file == rel and i.level == "error" for i in bundle.issues):
        return
    _register(bundle.tasks, task.id, task, rel, bundle, path)
    if is_example:
        bundle.examples.add(task.id)


def _cross_checks(bundle: ContentBundle) -> None:
    for es in bundle.exam_sets.values():
        rel = bundle.sources[es.id]
        for tid in es.tasks:
            if tid not in bundle.tasks:
                bundle.issues.append(Issue(rel, None, f"sınav setindeki görev bulunamadı: {tid}"))
        for tid in es.tasks:
            t = bundle.tasks.get(tid)
            if t and t.exam_format not in (None, es.exam_format):
                bundle.issues.append(
                    Issue(
                        rel,
                        None,
                        f"{tid} ({t.exam_format}) bu sınav setinin sürümüyle ({es.exam_format}) uyuşmuyor",
                    )
                )
    for t in bundle.tasks.values():
        if t.strategy_id and t.strategy_id not in bundle.strategies:
            bundle.issues.append(
                Issue(
                    bundle.sources[t.id],
                    None,
                    f"strateji kartı yok: strategies/{t.strategy_id}.yaml",
                    level="warning",
                )
            )
