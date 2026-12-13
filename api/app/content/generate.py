"""İçerik üretim aracı (P03-T07, docs/05-icerik-uretim-sureci.md §2).

Akış: brief YAML → görev tipine özel istem şablonu (`tools/prompts/<KOD>.md`) → LLM gateway
(yalnızca ücretsiz açık modeller) → görev YAML'ı → otomatik kontroller:

1. Şema + görev tipi kuralları (`schema.py`, `task_type_rules.py`) ve ek biçim kontrolleri.
   Hata varsa hata listesiyle modelden düzeltme istenir (en fazla `--repairs` kez).
2. LanguageTool: görevdeki bütün Almanca metinler (boşluklar doğru cevapla doldurularak).
3. Çözüm testi: cevap anahtarı olmadan görev **başka bir sağlayıcıya** çözdürülür ve platformun
   puanlama motoruyla anahtara göre puanlanır. Tam puan değilse işaretlenir (belirsiz soru veya
   yanlış anahtar).

Hiç işaret yoksa `review_status: auto_checked`, varsa `draft` yazılır. İnsan incelemesi
(`format_reviewed`) bu aracın işi değildir (05 §3 kontrol listesi).

Kullanım (repo kökünden; Docker'da `content/` yazılabilir bağlanır, bkz. tools/generate_task.py):

    python3 tools/generate_task.py generate tools/briefs/lesen.yaml [--only les1-0001]
    python3 tools/generate_task.py check content/testdaf/lesen/LES-1/les1-0001.yaml [--promote]

`check`: elle düzeltilmiş bir görevde kontrolleri yeniden çalıştırır; `--promote` ile işaret
yoksa `draft` → `auto_checked` yapar.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import os
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from string import Template
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.attempts.scoring import score_item
from app.content.public import public_item
from app.content.schema import (
    REVIEW_ORDER,
    TOPICS,
    CategoryItem,
    GapSelectItem,
    Level,
    MatchItem,
    OrderItem,
    ReviewStatus,
    SingleChoiceItem,
    StimulusKind,
    Task,
    TextSelectItem,
)
from app.content.task_type_rules import ALL_RULES, GENERIC, check_task_rules

log = logging.getLogger("app.content.generate")

# api/app/content/generate.py → repo kökü (Docker'da /app/app/content → /)
ROOT = Path(__file__).resolve().parents[3]
PROMPTS_DIR = Path(os.environ.get("GENERATE_PROMPTS_DIR", ROOT / "tools" / "prompts"))

TASK_KIND = "content_generate"
SOLVE_KIND = "content_solve"

# Seviyeye göre metin uzunluğu ve dil (05 §7: B1 sürümü daha kısa metin, daha basit dil)
LEVEL_NOTES = {
    "B1": (
        0.75,
        "Niveau B1: kurze, klare Sätze, Alltags- und Studienwortschatz, kaum Nominalstil. "
        "Die Ablenker sind eindeutig falsch, aber nicht absurd.",
    ),
    "B2": (
        1.0,
        "Niveau B2 (TDN 4): sachlicher Stil, einige Nebensätze und Nominalisierungen, "
        "Wortschatz aus Hochschule und Gesellschaft. Ablenker greifen Wörter aus dem Text auf.",
    ),
    "C1": (
        1.0,
        "Niveau C1 (TDN 5): wissenschaftsnaher Stil, komplexe Satzgefüge, Nominalstil, "
        "abstrakte Zusammenhänge. Ablenker sind plausibel und unterscheiden sich nur in Nuancen.",
    ),
}


# --------------------------------------------------------------------------- brief


class Brief(BaseModel):
    """Bir görevin siparişi (`tools/briefs/*.yaml`)."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[A-Za-z0-9_-]+$")
    task_type: str
    level: Level
    topics: list[str] = Field(min_length=1)
    thema: str = Field(min_length=3)  # konu, Almanca bir cümle
    hinweise: str = ""  # isteğe bağlı: metin türü, kategori/kavram çifti, grafik fikri …
    authors: list[str] = Field(default_factory=list)


def load_briefs(path: Path) -> list[Brief]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    raw = data.get("briefs", []) if isinstance(data, dict) and "briefs" in data else [data]
    briefs = [Brief.model_validate(b) for b in raw]
    for b in briefs:
        if b.task_type not in ALL_RULES:
            raise ValueError(f"{b.id}: bilinmeyen task_type {b.task_type}")
        unknown = [t for t in b.topics if t not in TOPICS]
        if unknown:
            raise ValueError(f"{b.id}: bilinmeyen konu(lar) {unknown}")
    return briefs


# --------------------------------------------------------------------------- LLM çıktısı


class DraftOut(BaseModel):
    """Modelin döndürdüğü kısım. Kimlik, seviye, süre ve meta alanlarını araç doldurur."""

    title: str
    instructions: str
    stimulus: list[dict[str, Any]] = Field(default_factory=list)
    items: list[dict[str, Any]]
    chart: dict[str, Any] | None = None  # grafik tanımı (LES-7, SCH-2): chart_generate için


class SolveOut(BaseModel):
    answers: dict[str, Any]


LLMCall = Callable[[list[dict[str, str]], type[BaseModel], str], Any]


@dataclass
class CheckReport:
    errors: list[str] = field(default_factory=list)  # yüklenemez
    flags: list[str] = field(default_factory=list)  # insan bakmalı (LanguageTool, çözüm testi)
    warnings: list[str] = field(default_factory=list)  # bilgi (uzunluk, süre)
    solve_points: tuple[int, int] | None = None

    @property
    def clean(self) -> bool:
        return not self.errors and not self.flags

    def lines(self) -> list[str]:
        out = [f"  HATA: {e}" for e in self.errors]
        out += [f"  İŞARET: {f}" for f in self.flags]
        out += [f"  uyarı: {w}" for w in self.warnings]
        if self.solve_points:
            out.append(f"  çözüm testi: {self.solve_points[0]}/{self.solve_points[1]}")
        return out


# --------------------------------------------------------------------------- istem


def _example_for(task_type: str, content_dir: Path) -> dict | None:
    """`_examples` içinde aynı tipteki ilk görev (istemde biçim örneği olarak)."""
    for path in sorted((content_dir / "_examples").glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("task_type") == task_type:
            return {k: data[k] for k in ("title", "instructions", "stimulus", "items") if k in data}
    return None


def build_messages(
    brief: Brief, prompts_dir: Path = PROMPTS_DIR, content_dir: Path | None = None
) -> list[dict[str, str]]:
    rule = ALL_RULES[brief.task_type]
    factor, level_note = LEVEL_NOTES.get(brief.level.value, (1.0, ""))
    lo, hi = rule.words or (0, 0)
    words = f"{round(lo * factor)}–{round(hi * factor)}" if rule.words else "—"
    values = {
        "level": brief.level.value,
        "level_hinweis": level_note,
        "thema": brief.thema,
        "hinweise": brief.hinweise or "keine",
        "woerter": words,
        "aufgabe": rule.name,
    }
    base = Template((prompts_dir / "_base.md").read_text(encoding="utf-8")).safe_substitute(values)
    spec_path = prompts_dir / f"{brief.task_type}.md"
    if not spec_path.exists():
        raise FileNotFoundError(f"istem şablonu yok: {spec_path}")
    spec = Template(spec_path.read_text(encoding="utf-8")).safe_substitute(values)
    user = spec
    example = _example_for(brief.task_type, content_dir) if content_dir else None
    if example:
        user += (
            "\n\n## Beispiel für das JSON-Format (anderes Thema, NICHT übernehmen)\n\n"
            + json.dumps(example, ensure_ascii=False, indent=1)
        )
    return [{"role": "system", "content": base}, {"role": "user", "content": user}]


# --------------------------------------------------------------------------- birleştirme


def assemble(brief: Brief, draft: DraftOut, *, model_label: str, today: dt.date) -> dict:
    rule = ALL_RULES[brief.task_type]
    generic = brief.task_type in GENERIC
    task: dict[str, Any] = {
        "id": brief.id,
        "schema_version": 1,
        "task_type": brief.task_type,
    }
    if not generic:
        task["exam_format"] = rule.exam_format.value if rule.exam_format else None
    task |= {
        "skill": rule.skill.value,
        "level": brief.level.value,
        "topics": list(brief.topics),
        "title": draft.title.strip(),
        "instructions": " ".join(draft.instructions.split()),
    }
    if rule.work_seconds:
        task["timing"] = {"work_seconds": rule.work_seconds}
    if draft.stimulus:
        task["stimulus"] = draft.stimulus
    task["items"] = draft.items
    task["scoring"] = {"mode": "auto"}
    if not generic:
        task["strategy_id"] = brief.task_type
    task["meta"] = {
        "origin": "ai_draft",
        "authors": [f"KI-Entwurf ({model_label})", *brief.authors],
        "review_status": ReviewStatus.DRAFT.value,
        "license": "internal",
        "created_at": today,
    }
    return task


# --------------------------------------------------------------------------- kontroller


def _fmt_validation(exc: ValidationError) -> list[str]:
    out = []
    for err in exc.errors():
        loc = ".".join(str(p) for p in err["loc"] if not str(p).endswith("Item"))
        out.append(f"{loc or '(Wurzel)'}: {err['msg'].removeprefix('Value error, ')}")
    return out


def extra_checks(task: Task) -> list[str]:
    """Şemada olmayan ama arayüzün dayandığı biçim kuralları (P03 devir notları)."""
    errors: list[str] = []
    bodies = " ".join(s.body or "" for s in task.stimulus if s.kind == StimulusKind.TEXT)
    norm = " ".join(bodies.split())
    for item in task.items:
        if task.task_type == "LES-4" and isinstance(item, MatchItem):
            for t in item.targets:
                if " ".join(t.text.split()) not in norm:
                    errors.append(
                        f"LES-4 Ziel {t.id}: Text muss wörtlich im Lesetext stehen: „{t.text}“"
                    )
        if isinstance(item, SingleChoiceItem | GapSelectItem):
            opts = item.options if isinstance(item, SingleChoiceItem) else []
            texts = [o.text.strip().lower() for o in opts]
            if len(texts) != len(set(texts)):
                errors.append(f"{item.id}: doppelte Antwortoptionen")
    if task.task_type == "LES-7" and not any(s.kind == StimulusKind.CHART for s in task.stimulus):
        errors.append("LES-7: es fehlt eine Grafik (stimulus kind: chart mit data)")
    return errors


def german_texts(task: Task) -> list[tuple[str, str]]:
    """(yer, metin) çiftleri: LanguageTool'a gidecek bütün Almanca metinler."""
    out: list[tuple[str, str]] = [("title", task.title), ("instructions", task.instructions)]
    for s in task.stimulus:
        if s.body:
            out.append((f"stimulus.{s.id}", s.body))
    for item in task.items:
        p = f"items.{item.id}"
        if item.prompt:
            out.append((f"{p}.prompt", item.prompt))
        match item:
            case GapSelectItem():
                text = item.text
                for g in item.gaps:
                    word = next(o.text for o in g.options if o.id == item.answer[g.id])
                    text = text.replace("{{" + g.id + "}}", word)
                out.append((f"{p}.text", text))
            case SingleChoiceItem():
                out += [(f"{p}.{o.id}", o.text) for o in item.options]
            case OrderItem():
                order = {pt.id: pt.text for pt in item.parts}
                out.append((f"{p}.parts", " ".join(order[i] for i in item.answer)))
            case MatchItem():
                out += [(f"{p}.{o.id}", o.text) for o in [*item.targets, *item.options]]
            case CategoryItem():
                out += [(f"{p}.{o.id}", o.text) for o in item.statements]
            case TextSelectItem():
                out.append((f"{p}.segments", " ".join(s.text for s in item.segments)))
    return out


# Kısa seçenek ifadeleri („einen Vorschlag machen“) cümle değildir; bu kurallar orada yanlış alarm verir.
FRAGMENT_IGNORED_RULES = {"UPPERCASE_SENTENCE_START"}


def _is_fragment(text: str) -> bool:
    return not text.rstrip().endswith((".", "!", "?", "…", "“", '"'))


def languagetool_flags(task: Task, checker: Callable[[str], list]) -> list[str]:
    flags = []
    for where, text in german_texts(task):
        for issue in checker(text):
            if issue.rule_id in FRAGMENT_IGNORED_RULES and _is_fragment(text):
                continue
            ctx = text[max(0, issue.start - 25) : issue.end + 25].replace("\n", " ")
            fix = f" → {issue.suggestion}" if issue.suggestion else ""
            flags.append(
                f"LanguageTool {where}: „{issue.original}“{fix} ({issue.rule_id}) … {ctx} …"
            )
    return flags


SOLVE_SYSTEM = (
    "Du bist eine Testperson in einer Deutschprüfung auf Niveau C1. Löse die Aufgabe sorgfältig "
    "nur mit Hilfe der Texte. Antworte ausschließlich als JSON: "
    '{"answers": {"<item-id>": <Antwort>}}. Antwortformat je Itemtyp: single_choice → Options-ID '
    '(String); gap_select → {"<gap-id>": "<Options-ID>"}; match → {"<target-id>": "<Options-ID>"} '
    '(jede Option höchstens einmal); category → {"<statement-id>": "<Kategorie-ID>"}; order → '
    "Liste der Teil-IDs in richtiger Reihenfolge; text_select → Liste der Segment-IDs (genau "
    "select_count Stück); short_answer → kurzer Text."
)


def solve_messages(task: Task) -> list[dict[str, str]]:
    public = {
        "instructions": task.instructions,
        "texts": [
            {"title": s.title, "text": s.body or s.transcript, "data": s.data}
            for s in task.stimulus
        ],
        "items": [
            {"type": i.type, **public_item(i, task.id).model_dump(exclude_none=True)}
            for i in task.items
        ],
    }
    return [
        {"role": "system", "content": SOLVE_SYSTEM},
        {"role": "user", "content": json.dumps(public, ensure_ascii=False, indent=1)},
    ]


def solve_flags(task: Task, solver: LLMCall) -> tuple[list[str], tuple[int, int] | None]:
    try:
        result = solver(solve_messages(task), SolveOut, SOLVE_KIND)
    except Exception as exc:  # noqa: BLE001 - test yapılamadı, işaretle
        return [f"Lösungstest nicht möglich: {type(exc).__name__}"], None
    answers = result.data.get("answers", {})
    if not isinstance(answers, dict):
        answers = {}
    if len(task.items) == 1 and task.items[0].id not in answers and answers:
        answers = {task.items[0].id: answers}  # model iç sözlüğü doğrudan döndürdü
    flags, got, total = [], 0, 0
    for item in task.items:
        response = answers.get(item.id)
        if isinstance(response, dict) and "answer" in response and len(response) == 1:
            response = response["answer"]
        score = score_item(item, response)
        got += score.points
        total += score.max_points
        if score.points < score.max_points:
            key = getattr(item, "answer", None)
            flags.append(
                f"Lösungstest {item.id}: {score.points}/{score.max_points} "
                f"(Modell: {json.dumps(response, ensure_ascii=False)}, "
                f"Schlüssel: {json.dumps(key, ensure_ascii=False)})"
            )
    return flags, (got, total)


def check_task_data(
    data: dict,
    *,
    lt_checker: Callable[[str], list] | None,
    solver: LLMCall | None,
) -> tuple[Task | None, CheckReport]:
    report = CheckReport()
    try:
        task = Task.model_validate(data)
    except ValidationError as exc:
        report.errors = _fmt_validation(exc)
        return None, report
    errors, warnings = check_task_rules(task)
    report.errors = errors + extra_checks(task)
    report.warnings = warnings
    if report.errors:
        return task, report
    if lt_checker is not None:
        try:
            report.flags += languagetool_flags(task, lt_checker)
        except Exception as exc:  # noqa: BLE001
            report.flags.append(f"LanguageTool nicht erreichbar: {type(exc).__name__}")
    if solver is not None:
        flags, points = solve_flags(task, solver)
        report.flags += flags
        report.solve_points = points
    return task, report


# --------------------------------------------------------------------------- üretim


def generate_one(
    brief: Brief,
    *,
    llm: LLMCall,
    solver: LLMCall | None,
    lt_checker: Callable[[str], list] | None,
    content_dir: Path,
    prompts_dir: Path = PROMPTS_DIR,
    repairs: int = 2,
    today: dt.date | None = None,
) -> tuple[dict | None, CheckReport]:
    today = today or dt.date.today()
    messages = build_messages(brief, prompts_dir, content_dir)
    report = CheckReport()
    for attempt in range(repairs + 1):
        result = llm(messages, DraftOut, TASK_KIND)
        draft = DraftOut.model_validate(result.data)
        label = f"{result.provider}/{result.model}"
        data = assemble(brief, draft, model_label=label, today=today)
        # düzeltme turlarında çözüm testi ve LanguageTool yalnızca son geçerli sürümde çalışır
        task, report = check_task_data(data, lt_checker=None, solver=None)
        # Uzunluk yalnızca uyarıdır, ama üretimde bir düzeltme turu ister (son turda kabul edilir)
        length = [w for w in report.warnings if "kelime" in w] if attempt < repairs else []
        if not report.errors and not length:
            break
        problems = report.errors + [_length_request(brief, w) for w in length]
        log.info("generate %s: Versuch %d, %d Probleme", brief.id, attempt + 1, len(problems))
        messages = [
            *messages,
            {"role": "assistant", "content": json.dumps(result.data, ensure_ascii=False)},
            {
                "role": "user",
                "content": "Die Aufgabe ist noch nicht gültig. Korrigiere diese Fehler und gib "
                "das vollständige JSON erneut aus:\n- " + "\n- ".join(problems),
            },
        ]
    if report.errors:
        return data, report
    _, report = check_task_data(data, lt_checker=lt_checker, solver=solver)
    if report.clean:
        data["meta"]["review_status"] = ReviewStatus.AUTO_CHECKED.value
    if draft.chart:
        data["_chart"] = draft.chart
    return data, report


def _length_request(brief: Brief, warning: str) -> str:
    factor, _ = LEVEL_NOTES.get(brief.level.value, (1.0, ""))
    lo, hi = ALL_RULES[brief.task_type].words or (0, 0)
    n = re.search(r"metin (\d+) kelime", warning)
    have = n.group(1) if n else "?"
    return (
        f"Das Lesematerial hat {have} Wörter, Ziel sind {round(lo * factor)}–{round(hi * factor)} "
        "Wörter. Passe die Länge des Textes an (Lücken, Fragen und Lösungen bleiben stimmig)."
    )


# --------------------------------------------------------------------------- YAML yazımı


class _Dumper(yaml.SafeDumper):
    pass


class _Flow(dict):
    pass


def _str_repr(dumper: yaml.SafeDumper, value: str):
    style = "|" if "\n" in value else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


def _flow_repr(dumper: yaml.SafeDumper, value: _Flow):
    return dumper.represent_mapping("tag:yaml.org,2002:map", value.items(), flow_style=True)


_Dumper.add_representer(str, _str_repr)
_Dumper.add_representer(_Flow, _flow_repr)

_FLOW_KEYS = ({"id", "text"}, {"id", "text", "selectable"})


def _flowify(value: Any) -> Any:
    """Seçenek/parça/segment satırlarını `{id: a, text: "..."}` biçiminde yaz (okunaklı)."""
    if isinstance(value, dict):
        if set(value) in _FLOW_KEYS and "\n" not in str(value.get("text", "")):
            return _Flow(value)
        out = {k: _flowify(v) for k, v in value.items()}
        short = all(isinstance(v, str) and len(v) < 40 for v in out.values())
        if out and short and len(out) <= 8 and all(len(k) < 20 for k in out):
            return _Flow(out)  # answer: {g1: a, g2: b}
        return out
    if isinstance(value, list):
        return [_flowify(v) for v in value]
    return value


def dump_task(data: dict) -> str:
    clean = {k: v for k, v in data.items() if not k.startswith("_")}
    return yaml.dump(
        _flowify(clean), Dumper=_Dumper, allow_unicode=True, sort_keys=False, width=100
    )


def task_path(content_dir: Path, task_type: str, task_id: str) -> Path:
    rule = ALL_RULES[task_type]
    top = "uebungen" if task_type in GENERIC else "testdaf"
    return content_dir / top / rule.skill.value / task_type / f"{task_id}.yaml"


def chart_source(task_id: str, task_rel: str, chart: dict, stimulus_id: str) -> str:
    """`content/media/_sources/<id>.chart.yaml` (P03-T06 aracı PNG'yi buradan üretir)."""
    spec = {
        "id": task_id,
        "task": task_rel,
        "stimulus": stimulus_id,
        "type": chart.get("type", "bar"),
        "title": chart.get("title", ""),
        "x": chart.get("x", ""),
        "series": chart.get("series", []),
        "y_label": chart.get("y_label"),
        "unit": chart.get("unit"),
        "source": chart.get("source", "Quelle: fiktive Daten"),
        "data": chart.get("rows", []),
    }
    head = (
        "# Grafik tanımı (P03-T06), generate_task ile üretildi. PNG için:\n"
        f"# python tools/chart_generate.py content/media/_sources/{task_id}.chart.yaml\n"
    )
    return head + dump_task({k: v for k, v in spec.items() if v is not None})


# --------------------------------------------------------------------------- CLI


SOLVER_PREFERENCE = ["cloudflare", "openrouter", "groq_alt", "groq", "ollama"]


def _gateways(chain: str | None):
    """Taslak ve çözüm için iki gateway (uzun süre bütçesi; çözüm başka sağlayıcıyla)."""
    from app.ai.cache import DbCache
    from app.ai.llm_gateway import LLMGateway, load_providers
    from app.core.config import get_settings

    update: dict[str, Any] = {
        "llm_deadline_seconds": 240.0,
        "llm_timeout_seconds": 120.0,
        "llm_temperature": 0.7,
    }
    if chain:
        update["llm_provider_chain"] = chain
    settings = get_settings().model_copy(update=update)
    providers = load_providers(settings)
    if not providers:
        raise SystemExit("LLM sağlayıcısı yok (.env anahtarlarını kontrol edin)")
    cache = DbCache() if settings.ai_cache_enabled else None
    drafter = LLMGateway(providers, settings=settings, cache=cache)
    solve_settings = settings.model_copy(update={"llm_temperature": 0.0})

    def solver_for(draft_provider: str) -> LLMCall:
        rank = {n: i for i, n in enumerate(SOLVER_PREFERENCE)}
        others = [p for p in providers if p.name != draft_provider] or providers
        # farklı model ailesi önce (gpt-oss taslağını Llama çözsün)
        others = sorted(others, key=lambda p: rank.get(p.name, len(rank)))
        gw = LLMGateway(others, settings=solve_settings, cache=cache)
        return gw.complete_json

    return drafter, solver_for


def _lt_checker():
    from app.ai.languagetool import LanguageToolClient

    client = LanguageToolClient()
    return client.check


def _write(path: Path, text: str, force: bool) -> bool:
    if path.exists() and not force:
        print(f"  atlandı: {path} zaten var (--force ile üzerine yazılır)")
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True


def cmd_generate(args) -> int:
    from app.core.config import get_settings

    content_dir = Path(args.content_dir or get_settings().content_dir)
    drafter, solver_for = _gateways(args.chain)
    lt = None if args.no_languagetool else _lt_checker()
    failed = 0
    for brief_file in args.briefs:
        for brief in load_briefs(Path(brief_file)):
            if args.only and brief.id not in args.only:
                continue
            path = task_path(content_dir, brief.task_type, brief.id)
            if path.exists() and not args.force:
                print(f"{brief.id}: zaten var, atlandı ({path})")
                continue
            print(f"{brief.id} ({brief.task_type}, {brief.level.value}) üretiliyor …", flush=True)

            used: dict[str, str] = {}

            def llm(messages, schema, kind, _used=used):
                res = drafter.complete_json(messages, schema, kind)
                _used["provider"] = res.provider
                return res

            def solver(messages, schema, kind, _used=used):
                return solver_for(_used.get("provider", ""))(messages, schema, kind)

            try:
                data, report = generate_one(
                    brief,
                    llm=llm,
                    solver=None if args.no_solve else solver,
                    lt_checker=lt,
                    content_dir=content_dir,
                    repairs=args.repairs,
                )
            except Exception as exc:  # noqa: BLE001 - bir brief diğerlerini durdurmasın
                print(f"  BAŞARISIZ: {type(exc).__name__}: {exc}")
                failed += 1
                continue
            for line in report.lines():
                print(line)
            if report.errors and not args.keep_invalid:
                print("  yazılmadı (hata var; --keep-invalid ile yine de yazılır)")
                failed += 1
                continue
            chart = data.pop("_chart", None) if data else None
            if args.dry_run:
                print(dump_task(data))
                continue
            try:
                _write(path, dump_task(data), True)
            except OSError as exc:
                print(f"  YAZILAMADI: {exc}")
                failed += 1
                continue
            print(f"  → {path} ({data['meta']['review_status']})")
            if chart:
                stim = next(
                    (s["id"] for s in data.get("stimulus", []) if s.get("kind") == "chart"), "s2"
                )
                rel = f"content/{path.relative_to(content_dir).as_posix()}"
                src = content_dir / "media" / "_sources" / f"{brief.id}.chart.yaml"
                if _write(src, chart_source(brief.id, rel, chart, stim), True):
                    print(f"  → {src} (PNG: tools/chart_generate.py)")
    return 1 if failed else 0


def cmd_check(args) -> int:
    drafter, solver_for = _gateways(args.chain)
    lt = None if args.no_languagetool else _lt_checker()
    bad = 0
    for file in args.files:
        path = Path(file)
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        authors = " ".join(data.get("meta", {}).get("authors", []))
        draft_provider = next((p.name for p in drafter.providers if f"({p.name}/" in authors), "")
        solver = None if args.no_solve else solver_for(draft_provider)
        _, report = check_task_data(data, lt_checker=lt, solver=solver)
        print(f"{path.name}: {'temiz' if report.clean else 'bakılmalı'}")
        for line in report.lines():
            print(line)
        status = data.get("meta", {}).get("review_status", "draft")
        if args.promote and report.clean and status == ReviewStatus.DRAFT.value:
            text = path.read_text(encoding="utf-8")
            text = re.sub(r"(?m)^(\s*review_status:\s*)draft\s*$", r"\1auto_checked", text)
            path.write_text(text, encoding="utf-8")
            print("  → review_status: auto_checked")
        if not report.clean:
            bad += 1
        elif REVIEW_ORDER.index(ReviewStatus(status)) < 1 and not args.promote:
            print("  (temiz; --promote ile auto_checked yapılabilir)")
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Fluencify içerik üretimi (P03-T07)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--chain", help="sağlayıcı zinciri (varsayılan: LLM_PROVIDER_CHAIN)")
    common.add_argument("--no-solve", action="store_true", help="çözüm testini atla")
    common.add_argument("--no-languagetool", action="store_true", help="LanguageTool'u atla")

    g = sub.add_parser("generate", parents=[common], help="brief → görev YAML")
    g.add_argument("briefs", nargs="+", help="brief dosyaları (tools/briefs/*.yaml)")
    g.add_argument("--only", nargs="*", help="yalnızca bu brief kimlikleri")
    g.add_argument("--force", action="store_true", help="var olan görevin üzerine yaz")
    g.add_argument("--dry-run", action="store_true", help="yazmadan ekrana bas")
    g.add_argument("--keep-invalid", action="store_true", help="hatalı taslağı da yaz")
    g.add_argument("--repairs", type=int, default=2, help="düzeltme turu sayısı")
    g.add_argument("--content-dir", help="varsayılan: CONTENT_DIR")
    g.set_defaults(func=cmd_generate)

    c = sub.add_parser("check", parents=[common], help="var olan görevi yeniden kontrol et")
    c.add_argument("files", nargs="+")
    c.add_argument("--promote", action="store_true", help="temizse draft → auto_checked")
    c.set_defaults(func=cmd_check)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
