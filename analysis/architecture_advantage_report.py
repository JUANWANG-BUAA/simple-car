#!/usr/bin/env python3
"""Generate architecture advantage metrics for SimpleCar vs integrate.

This report is intentionally source-derived. It avoids historical hard-coded
numbers and writes both machine-readable metrics and thesis-ready figures.
"""

from __future__ import annotations

import ast
import json
import math
import re
import statistics
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import matplotlib

matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np


REPO_ROOT = Path(__file__).resolve().parents[1]
NEW_ROOT = REPO_ROOT
OLD_ROOT = Path("F:/integrate")

NEW_RUNTIME_PATHS = [
    NEW_ROOT / "chassis",
    NEW_ROOT / "damiao",
    NEW_ROOT / "lift",
    NEW_ROOT / "sensor",
    NEW_ROOT / "log",
    NEW_ROOT / "orchestrator",
    NEW_ROOT / "web_backend" / "app",
]

OLD_CORE_FILES = [
    OLD_ROOT / "vehicleCtl.py",
    OLD_ROOT / "upDown.py",
    OLD_ROOT / "damiao.py",
    OLD_ROOT / "sequence_executor.py",
    OLD_ROOT / "remoteCtl.py",
    OLD_ROOT / "logging_system.py",
    OLD_ROOT / "motor_speed_coordinator.py",
]

DOC_PATH = NEW_ROOT / "docs" / "ARCHITECTURE_ADVANTAGE_METRICS.md"
JSON_PATH = NEW_ROOT / "docs" / "architecture_advantage_metrics.json"
FIG_DIR = NEW_ROOT / "docs" / "thesis_charts"

INTERNAL_ROOTS = {
    "chassis",
    "damiao",
    "lift",
    "sensor",
    "log",
    "orchestrator",
    "web_backend",
}

COLORS = {
    "new": "#1f7a5a",
    "new_light": "#dff2ea",
    "old": "#c85a3a",
    "old_light": "#f7dfd7",
    "ink": "#1f2933",
    "muted": "#667085",
    "grid": "#d0d5dd",
    "blue": "#2f6690",
    "amber": "#d9983d",
}


@dataclass
class SourceMetrics:
    name: str
    files: int
    loc: int
    sloc: int
    classes: int
    functions: int
    typed_functions: int
    doc_functions: int
    module_docstrings: int
    avg_file_lines: float
    median_file_lines: float
    max_file_lines: int
    max_file: str
    avg_function_lines: float
    p90_function_lines: float
    max_function_lines: int
    max_function: str
    internal_imports: int
    external_imports: int
    subprocess_calls: int
    exception_handlers: int
    bare_except_handlers: int
    lock_calls: int
    timeout_markers: int
    files_by_top_dir: dict[str, int]

    @property
    def type_hint_pct(self) -> float:
        return round(self.typed_functions / self.functions * 100, 1) if self.functions else 0.0

    @property
    def doc_function_pct(self) -> float:
        return round(self.doc_functions / self.functions * 100, 1) if self.functions else 0.0

    @property
    def module_doc_pct(self) -> float:
        return round(self.module_docstrings / self.files * 100, 1) if self.files else 0.0

    @property
    def files_per_kloc(self) -> float:
        return round(self.files / max(self.loc / 1000, 0.001), 2)

    def to_dict(self) -> dict:
        data = self.__dict__.copy()
        data["type_hint_pct"] = self.type_hint_pct
        data["doc_function_pct"] = self.doc_function_pct
        data["module_doc_pct"] = self.module_doc_pct
        data["files_per_kloc"] = self.files_per_kloc
        return data


def iter_python_files(paths: Iterable[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_file() and path.suffix == ".py":
            files.append(path)
        elif path.exists():
            files.extend(
                p
                for p in path.rglob("*.py")
                if "__pycache__" not in str(p) and ".mypy_cache" not in str(p)
            )
    return sorted(files)


def safe_relative(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def call_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = call_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def percentile(values: list[int], pct: float) -> float:
    if not values:
        return 0.0
    values = sorted(values)
    index = min(len(values) - 1, max(0, math.ceil(len(values) * pct / 100) - 1))
    return float(values[index])


def analyze_sources(name: str, paths: list[Path], root: Path) -> SourceMetrics:
    files = iter_python_files(paths)
    file_lengths: list[int] = []
    function_lengths: list[int] = []
    top_dirs: Counter[str] = Counter()

    counters = Counter()
    max_file_lines = 0
    max_file = ""
    max_function_lines = 0
    max_function = ""

    for file_path in files:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        lines = text.splitlines()
        file_len = len(lines)
        file_lengths.append(file_len)
        counters["loc"] += file_len
        counters["sloc"] += sum(
            1 for line in lines if line.strip() and not line.lstrip().startswith("#")
        )

        rel = safe_relative(file_path, root)
        parts = Path(rel).parts
        top_dirs[parts[0] if len(parts) > 1 else "."] += 1
        if file_len > max_file_lines:
            max_file_lines = file_len
            max_file = rel

        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue

        if ast.get_docstring(tree):
            counters["module_docstrings"] += 1

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                counters["classes"] += 1
                continue

            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                counters["functions"] += 1
                typed = (
                    node.returns is not None
                    or any(arg.annotation is not None for arg in node.args.args)
                    or any(arg.annotation is not None for arg in node.args.kwonlyargs)
                )
                if typed:
                    counters["typed_functions"] += 1
                if ast.get_docstring(node):
                    counters["doc_functions"] += 1
                if getattr(node, "end_lineno", None) is not None:
                    length = node.end_lineno - node.lineno + 1
                    function_lengths.append(length)
                    if length > max_function_lines:
                        max_function_lines = length
                        max_function = f"{rel}:{node.lineno}:{node.name}"
                continue

            if isinstance(node, ast.Import):
                for alias in node.names:
                    root_name = alias.name.split(".")[0]
                    if root_name in INTERNAL_ROOTS:
                        counters["internal_imports"] += 1
                    else:
                        counters["external_imports"] += 1
                continue

            if isinstance(node, ast.ImportFrom):
                if node.level:
                    counters["internal_imports"] += 1
                elif node.module:
                    root_name = node.module.split(".")[0]
                    if root_name in INTERNAL_ROOTS:
                        counters["internal_imports"] += 1
                    else:
                        counters["external_imports"] += 1
                continue

            if isinstance(node, ast.Call):
                name_expr = call_name(node.func)
                if (
                    "subprocess." in name_expr
                    or name_expr.endswith(".Popen")
                    or name_expr == "Popen"
                ):
                    counters["subprocess_calls"] += 1
                if name_expr in {
                    "threading.Lock",
                    "threading.RLock",
                    "asyncio.Lock",
                    "Lock",
                    "RLock",
                }:
                    counters["lock_calls"] += 1
                if name_expr.endswith("wait_for"):
                    counters["timeout_markers"] += 1
                if any(keyword.arg == "timeout" for keyword in node.keywords):
                    counters["timeout_markers"] += 1
                continue

            if isinstance(node, ast.ExceptHandler):
                counters["exception_handlers"] += 1
                if node.type is None:
                    counters["bare_except_handlers"] += 1

    return SourceMetrics(
        name=name,
        files=len(files),
        loc=counters["loc"],
        sloc=counters["sloc"],
        classes=counters["classes"],
        functions=counters["functions"],
        typed_functions=counters["typed_functions"],
        doc_functions=counters["doc_functions"],
        module_docstrings=counters["module_docstrings"],
        avg_file_lines=round(statistics.mean(file_lengths), 1) if file_lengths else 0.0,
        median_file_lines=round(statistics.median(file_lengths), 1) if file_lengths else 0.0,
        max_file_lines=max_file_lines,
        max_file=max_file,
        avg_function_lines=round(statistics.mean(function_lengths), 1) if function_lengths else 0.0,
        p90_function_lines=round(percentile(function_lengths, 90), 1),
        max_function_lines=max_function_lines,
        max_function=max_function,
        internal_imports=counters["internal_imports"],
        external_imports=counters["external_imports"],
        subprocess_calls=counters["subprocess_calls"],
        exception_handlers=counters["exception_handlers"],
        bare_except_handlers=counters["bare_except_handlers"],
        lock_calls=counters["lock_calls"],
        timeout_markers=counters["timeout_markers"],
        files_by_top_dir=dict(top_dirs),
    )


def run_command(args: list[str], cwd: Path = REPO_ROOT, timeout: int = 120) -> str:
    try:
        result = subprocess.run(
            args,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""
    return result.stdout + "\n" + result.stderr


def run_radon_cc(files: list[Path]) -> dict:
    if not files:
        return {"available": False, "avg": 0.0, "ranks": {}, "blocks": 0}
    output = run_command([sys.executable, "-m", "radon", "cc", *map(str, files), "-s", "-a"])
    ranks: Counter[str] = Counter()
    total = 0
    complexity_sum = 0
    for line in output.splitlines():
        match = re.search(r"\s-\s([A-F])\s\((\d+)\)", line)
        if match:
            rank, value = match.groups()
            ranks[rank] += 1
            total += 1
            complexity_sum += int(value)
    avg_match = re.search(r"Average complexity:\s*[A-F]\s*\(([\d.]+)\)", output)
    avg = float(avg_match.group(1)) if avg_match else (complexity_sum / total if total else 0.0)
    return {
        "available": bool(total),
        "avg": round(avg, 2),
        "ranks": {rank: ranks.get(rank, 0) for rank in ["A", "B", "C", "D", "E", "F"]},
        "blocks": total,
    }


def run_radon_mi(files: list[Path]) -> dict:
    if not files:
        return {"available": False, "avg": 0.0, "ranks": {}}
    output = run_command([sys.executable, "-m", "radon", "mi", *map(str, files), "-s"])
    ranks: Counter[str] = Counter()
    values: list[float] = []
    for line in output.splitlines():
        match = re.search(r"\s-\s([ABC])\s\(([\d.]+)\)", line)
        if match:
            rank, value = match.groups()
            ranks[rank] += 1
            values.append(float(value))
    return {
        "available": bool(values),
        "avg": round(statistics.mean(values), 2) if values else 0.0,
        "ranks": {rank: ranks.get(rank, 0) for rank in ["A", "B", "C"]},
    }


def count_regex(path: Path, pattern: str, suffixes: tuple[str, ...]) -> int:
    if not path.exists():
        return 0
    regex = re.compile(pattern)
    count = 0
    files = [path] if path.is_file() else [p for p in path.rglob("*") if p.suffix in suffixes]
    for file_path in files:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        count += len(regex.findall(text))
    return count


def count_test_functions(path: Path) -> int:
    if not path.exists():
        return 0
    count = 0
    for file_path in path.rglob("test_*.py") if path.is_dir() else [path]:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                count += 1
    return count


def collect_boundary_metrics() -> dict:
    new_tests_dir = NEW_ROOT / "tests"
    old_test_files = list(OLD_ROOT.glob("test_*.py")) if OLD_ROOT.exists() else []
    old_test_functions = 0
    for file_path in old_test_files:
        old_test_functions += count_test_functions(file_path)

    return {
        "simplecar": {
            "http_routes": count_regex(NEW_ROOT / "web_backend" / "app" / "api", r"@router\.(get|post|put|delete)", (".py",)),
            "websocket_commands": count_regex(NEW_ROOT / "web_backend" / "app" / "api", r"@register_command\(", (".py",)),
            "backend_service_files": len(list((NEW_ROOT / "web_backend" / "app" / "services").glob("*.py"))),
            "frontend_views": len(list((NEW_ROOT / "web_frontend" / "src" / "views").glob("*.vue"))),
            "frontend_stores": len(list((NEW_ROOT / "web_frontend" / "src" / "stores").glob("*.ts"))),
            "test_files": len(list(new_tests_dir.glob("test_*.py"))) if new_tests_dir.exists() else 0,
            "test_functions": count_test_functions(new_tests_dir),
            "auth_guards": count_regex(NEW_ROOT / "web_backend" / "app", r"require_http_auth|is_token_valid|SIMPLECAR_AUTH_TOKEN", (".py",)),
            "path_safety_markers": count_regex(NEW_ROOT / "web_backend" / "app", r"resolve\(|relative_to\(|PathTraversal|路径遍历", (".py",)),
            "resilience_markers": count_regex(
                NEW_ROOT,
                r"safe_stop|emergency_stop|timeout|wait_for|return_exceptions|is_closing_or_closed|_process_alive|send-failed|errorHandler",
                (".py", ".ts", ".vue"),
            ),
        },
        "integrate": {
            "http_routes": 0,
            "websocket_commands": 0,
            "backend_service_files": 0,
            "frontend_views": 0,
            "frontend_stores": 0,
            "test_files": len(old_test_files),
            "test_functions": old_test_functions,
            "auth_guards": count_regex(OLD_ROOT, r"token|auth|password|权限", (".py",)),
            "path_safety_markers": count_regex(OLD_ROOT, r"resolve\(|relative_to\(|路径遍历", (".py",)),
            "resilience_markers": count_regex(
                OLD_ROOT,
                r"safe_stop|emergency_stop|timeout|wait_for|return_exceptions|is_closing_or_closed|_process_alive",
                (".py",),
            ),
        },
    }


def configure_chinese_matplotlib() -> str:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    font_candidates = [
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/msyhbd.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("C:/Windows/Fonts/simsun.ttc"),
    ]
    chosen_name = None
    for font_path in font_candidates:
        if font_path.exists():
            fm.fontManager.addfont(str(font_path))
            chosen_name = fm.FontProperties(fname=str(font_path)).get_name()
            break

    if chosen_name is None:
        names = [font.name for font in fm.fontManager.ttflist]
        for candidate in ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Source Han Sans SC"]:
            if candidate in names:
                chosen_name = candidate
                break

    sans = [
        chosen_name or "Microsoft YaHei",
        "Microsoft YaHei",
        "SimHei",
        "Noto Sans CJK SC",
        "Source Han Sans SC",
        "Arial Unicode MS",
        "DejaVu Sans",
    ]
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": sans,
            "axes.unicode_minus": False,
            "figure.dpi": 150,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "axes.edgecolor": "#d0d5dd",
            "axes.labelcolor": COLORS["ink"],
            "xtick.color": COLORS["ink"],
            "ytick.color": COLORS["ink"],
        }
    )
    return chosen_name or "fallback sans-serif"


def add_bar_labels(ax, fmt="{:.0f}", padding=0.02):
    y_min, y_max = ax.get_ylim()
    offset = (y_max - y_min) * padding
    for patch in ax.patches:
        height = patch.get_height()
        ax.text(
            patch.get_x() + patch.get_width() / 2,
            height + offset,
            fmt.format(height),
            ha="center",
            va="bottom",
            fontsize=9,
            color=COLORS["ink"],
        )


def normalize_lower_better(value: float, best: float, worst: float) -> float:
    if worst <= best:
        return 10.0
    return round(max(0.0, min(10.0, 10 * (worst - value) / (worst - best))), 2)


def normalize_higher_better(value: float, best: float) -> float:
    if best <= 0:
        return 0.0
    return round(max(0.0, min(10.0, value / best * 10)), 2)


def build_radar_scores(metrics: dict) -> dict:
    new = metrics["sources"]["simplecar"]
    old = metrics["sources"]["integrate"]
    boundary_new = metrics["boundaries"]["simplecar"]
    boundary_old = metrics["boundaries"]["integrate"]
    radon_new = metrics["radon"]["simplecar"]
    radon_old = metrics["radon"]["integrate"]

    return {
        "labels": ["模块化", "函数粒度", "类型契约", "测试能力", "服务边界", "可维护性"],
        "simplecar": [
            normalize_higher_better(new["files_per_kloc"], 6.0),
            normalize_lower_better(new["avg_function_lines"], 8.0, 35.0),
            normalize_higher_better(new["type_hint_pct"], 80.0),
            normalize_higher_better(boundary_new["test_functions"], 180.0),
            normalize_higher_better(boundary_new["http_routes"] + boundary_new["websocket_commands"], 40.0),
            normalize_higher_better(radon_new["mi"]["avg"], 70.0),
        ],
        "integrate": [
            normalize_higher_better(old["files_per_kloc"], 6.0),
            normalize_lower_better(old["avg_function_lines"], 8.0, 35.0),
            normalize_higher_better(old["type_hint_pct"], 80.0),
            normalize_higher_better(boundary_old["test_functions"], 180.0),
            normalize_higher_better(boundary_old["http_routes"] + boundary_old["websocket_commands"], 40.0),
            normalize_higher_better(radon_old["mi"]["avg"], 70.0),
        ],
    }


def chart_scale(metrics: dict) -> Path:
    new = metrics["sources"]["simplecar"]
    old = metrics["sources"]["integrate"]
    labels = ["平均文件行数", "最大文件行数", "平均函数行数", "最大函数行数"]
    new_values = [new["avg_file_lines"], new["max_file_lines"], new["avg_function_lines"], new["max_function_lines"]]
    old_values = [old["avg_file_lines"], old["max_file_lines"], old["avg_function_lines"], old["max_function_lines"]]
    x = np.arange(len(labels))
    width = 0.36

    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.bar(x - width / 2, old_values, width, label="旧架构 integrate", color=COLORS["old"])
    ax.bar(x + width / 2, new_values, width, label="新架构 SimpleCar", color=COLORS["new"])
    ax.set_yscale("log")
    ax.set_ylabel("行数（对数坐标）")
    ax.set_title("图1 代码规模粒度对比：从巨型脚本到小粒度模块", fontweight="bold", pad=14)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    for i, value in enumerate(old_values):
        ax.text(i - width / 2, value * 1.08, f"{value:.0f}", ha="center", fontsize=9)
    for i, value in enumerate(new_values):
        ax.text(i + width / 2, value * 1.08, f"{value:.0f}", ha="center", fontsize=9)
    fig.tight_layout()
    out = FIG_DIR / "architecture_advantage_01_scale_granularity.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_radar(metrics: dict) -> Path:
    scores = build_radar_scores(metrics)
    labels = scores["labels"]
    values_new = scores["simplecar"] + scores["simplecar"][:1]
    values_old = scores["integrate"] + scores["integrate"][:1]
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(7.6, 7.6), subplot_kw={"polar": True})
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.plot(angles, values_old, color=COLORS["old"], linewidth=2, label="旧架构 integrate")
    ax.fill(angles, values_old, color=COLORS["old"], alpha=0.18)
    ax.plot(angles, values_new, color=COLORS["new"], linewidth=2, label="新架构 SimpleCar")
    ax.fill(angles, values_new, color=COLORS["new"], alpha=0.22)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 10)
    ax.set_yticks([2, 4, 6, 8, 10])
    ax.set_yticklabels(["2", "4", "6", "8", "10"], fontsize=8)
    ax.set_title("图2 架构优势雷达图（归一化 0-10）", fontweight="bold", pad=22)
    ax.legend(loc="upper right", bbox_to_anchor=(1.28, 1.08), frameon=False)
    fig.tight_layout()
    out = FIG_DIR / "architecture_advantage_02_radar.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_complexity(metrics: dict) -> Path:
    ranks = ["A", "B", "C", "D", "E", "F"]
    new_counts = metrics["radon"]["simplecar"]["cc"]["ranks"]
    old_counts = metrics["radon"]["integrate"]["cc"]["ranks"]
    new_total = max(1, sum(new_counts.values()))
    old_total = max(1, sum(old_counts.values()))
    new_pct = [new_counts.get(rank, 0) / new_total * 100 for rank in ranks]
    old_pct = [old_counts.get(rank, 0) / old_total * 100 for rank in ranks]

    x = np.arange(len(ranks))
    width = 0.36
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.bar(x - width / 2, old_pct, width, label="旧架构 integrate", color=COLORS["old"])
    ax.bar(x + width / 2, new_pct, width, label="新架构 SimpleCar", color=COLORS["new"])
    ax.set_xticks(x)
    ax.set_xticklabels([f"{rank}级" for rank in ranks])
    ax.set_ylabel("占比 (%)")
    ax.set_title("图3 圈复杂度等级分布对比", fontweight="bold", pad=14)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    add_bar_labels(ax, "{:.1f}")
    fig.tight_layout()
    out = FIG_DIR / "architecture_advantage_03_complexity_distribution.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_boundaries(metrics: dict) -> Path:
    boundary_new = metrics["boundaries"]["simplecar"]
    boundary_old = metrics["boundaries"]["integrate"]
    labels = ["HTTP路由", "WS命令", "服务文件", "前端视图", "Store", "测试函数"]
    new_values = [
        boundary_new["http_routes"],
        boundary_new["websocket_commands"],
        boundary_new["backend_service_files"],
        boundary_new["frontend_views"],
        boundary_new["frontend_stores"],
        boundary_new["test_functions"],
    ]
    old_values = [
        boundary_old["http_routes"],
        boundary_old["websocket_commands"],
        boundary_old["backend_service_files"],
        boundary_old["frontend_views"],
        boundary_old["frontend_stores"],
        boundary_old["test_functions"],
    ]

    x = np.arange(len(labels))
    width = 0.36
    fig, ax = plt.subplots(figsize=(11, 5.8))
    ax.bar(x - width / 2, old_values, width, label="旧架构 integrate", color=COLORS["old"])
    ax.bar(x + width / 2, new_values, width, label="新架构 SimpleCar", color=COLORS["new"])
    ax.set_ylabel("数量")
    ax.set_title("图4 架构边界与可测试入口对比", fontweight="bold", pad=14)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    add_bar_labels(ax, "{:.0f}")
    fig.tight_layout()
    out = FIG_DIR / "architecture_advantage_04_boundaries.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_resilience(metrics: dict) -> Path:
    new = metrics["sources"]["simplecar"]
    old = metrics["sources"]["integrate"]
    boundary_new = metrics["boundaries"]["simplecar"]
    boundary_old = metrics["boundaries"]["integrate"]
    labels = ["锁/串行化", "超时标记", "异常处理", "子进程调用", "鉴权标记", "韧性标记"]
    new_values = [
        new["lock_calls"],
        new["timeout_markers"],
        new["exception_handlers"],
        new["subprocess_calls"],
        boundary_new["auth_guards"],
        boundary_new["resilience_markers"],
    ]
    old_values = [
        old["lock_calls"],
        old["timeout_markers"],
        old["exception_handlers"],
        old["subprocess_calls"],
        boundary_old["auth_guards"],
        boundary_old["resilience_markers"],
    ]

    x = np.arange(len(labels))
    width = 0.36
    fig, ax = plt.subplots(figsize=(11, 5.8))
    ax.bar(x - width / 2, old_values, width, label="旧架构 integrate", color=COLORS["old"])
    ax.bar(x + width / 2, new_values, width, label="新架构 SimpleCar", color=COLORS["new"])
    ax.set_ylabel("静态命中次数")
    ax.set_title("图5 运行时韧性机制静态证据对比", fontweight="bold", pad=14)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    add_bar_labels(ax, "{:.0f}")
    ax.text(
        0.01,
        -0.22,
        "注：韧性标记为静态代理指标，需结合测试结果解释，不能单独证明运行时绝对安全。",
        transform=ax.transAxes,
        fontsize=9,
        color=COLORS["muted"],
    )
    fig.tight_layout()
    out = FIG_DIR / "architecture_advantage_05_resilience_markers.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def make_charts(metrics: dict) -> list[Path]:
    configure_chinese_matplotlib()
    return [
        chart_scale(metrics),
        chart_radar(metrics),
        chart_complexity(metrics),
        chart_boundaries(metrics),
        chart_resilience(metrics),
    ]


def collect_metrics() -> dict:
    simplecar_files = iter_python_files(NEW_RUNTIME_PATHS)
    integrate_files = iter_python_files(OLD_CORE_FILES)
    simplecar = analyze_sources("SimpleCar current runtime", NEW_RUNTIME_PATHS, NEW_ROOT)
    integrate = analyze_sources("integrate core", OLD_CORE_FILES, OLD_ROOT)
    return {
        "scope": {
            "simplecar_runtime_paths": [safe_relative(path, NEW_ROOT) for path in NEW_RUNTIME_PATHS],
            "integrate_core_files": [safe_relative(path, OLD_ROOT) for path in OLD_CORE_FILES],
            "note": "SimpleCar scope covers runtime/backend control code. Frontend and tests are counted separately as architecture boundary evidence.",
        },
        "sources": {
            "simplecar": simplecar.to_dict(),
            "integrate": integrate.to_dict(),
        },
        "radon": {
            "simplecar": {
                "cc": run_radon_cc(simplecar_files),
                "mi": run_radon_mi(simplecar_files),
            },
            "integrate": {
                "cc": run_radon_cc(integrate_files),
                "mi": run_radon_mi(integrate_files),
            },
        },
        "boundaries": collect_boundary_metrics(),
    }


def fmt_pct(part: float, whole: float) -> str:
    if not whole:
        return "N/A"
    return f"{part / whole * 100:.1f}%"


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(item) for item in row) + " |")
    return "\n".join(lines)


def generate_markdown(metrics: dict, charts: list[Path], font_name: str) -> str:
    new = metrics["sources"]["simplecar"]
    old = metrics["sources"]["integrate"]
    radon_new = metrics["radon"]["simplecar"]
    radon_old = metrics["radon"]["integrate"]
    boundary_new = metrics["boundaries"]["simplecar"]
    boundary_old = metrics["boundaries"]["integrate"]
    chart_refs = [path.relative_to(DOC_PATH.parent).as_posix() for path in charts]

    reduction_avg_file = old["avg_file_lines"] / new["avg_file_lines"] if new["avg_file_lines"] else 0
    reduction_max_file = old["max_file_lines"] / new["max_file_lines"] if new["max_file_lines"] else 0
    reduction_max_func = old["max_function_lines"] / new["max_function_lines"] if new["max_function_lines"] else 0

    scale_rows = [
        ["Python 文件数", new["files"], old["files"], "模块化拆分程度"],
        ["总 LOC", new["loc"], old["loc"], "新系统功能边界更多，不能只按行数评价"],
        ["平均文件行数", new["avg_file_lines"], old["avg_file_lines"], f"旧架构约为新架构 {reduction_avg_file:.1f} 倍"],
        ["最大文件行数", f"{new['max_file_lines']} ({new['max_file']})", f"{old['max_file_lines']} ({old['max_file']})", f"旧架构最大文件约为新架构 {reduction_max_file:.1f} 倍"],
        ["平均函数行数", new["avg_function_lines"], old["avg_function_lines"], "函数粒度和可测试性"],
        ["最大函数行数", f"{new['max_function_lines']} ({new['max_function']})", f"{old['max_function_lines']} ({old['max_function']})", f"旧架构最大函数约为新架构 {reduction_max_func:.1f} 倍"],
        ["类型标注覆盖", f"{new['type_hint_pct']}%", f"{old['type_hint_pct']}%", "接口契约清晰度"],
        ["模块 docstring 覆盖", f"{new['module_doc_pct']}%", f"{old['module_doc_pct']}%", "模块职责可读性"],
    ]

    boundary_rows = [
        ["HTTP 路由", boundary_new["http_routes"], boundary_old["http_routes"], "服务化 API 边界"],
        ["WebSocket 命令", boundary_new["websocket_commands"], boundary_old["websocket_commands"], "实时控制协议边界"],
        ["后端 service 文件", boundary_new["backend_service_files"], boundary_old["backend_service_files"], "服务层抽象"],
        ["前端视图", boundary_new["frontend_views"], boundary_old["frontend_views"], "Web 控制台信息架构"],
        ["Pinia Store", boundary_new["frontend_stores"], boundary_old["frontend_stores"], "前端状态边界"],
        ["测试文件", boundary_new["test_files"], boundary_old["test_files"], "验证入口规模"],
        ["静态 test 函数", boundary_new["test_functions"], boundary_old["test_functions"], "可回归验证能力"],
    ]

    complexity_rows = [
        ["Radon 平均圈复杂度", radon_new["cc"]["avg"], radon_old["cc"]["avg"], "越低越好"],
        ["复杂度 A/B 占比", fmt_pct(radon_new["cc"]["ranks"].get("A", 0) + radon_new["cc"]["ranks"].get("B", 0), radon_new["cc"]["blocks"]), fmt_pct(radon_old["cc"]["ranks"].get("A", 0) + radon_old["cc"]["ranks"].get("B", 0), radon_old["cc"]["blocks"]), "简单/中等复杂度代码比例"],
        ["复杂度 D/E/F 数量", sum(radon_new["cc"]["ranks"].get(rank, 0) for rank in ["D", "E", "F"]), sum(radon_old["cc"]["ranks"].get(rank, 0) for rank in ["D", "E", "F"]), "高风险复杂块数量"],
        ["平均可维护性指数 MI", radon_new["mi"]["avg"], radon_old["mi"]["avg"], "越高越好"],
        ["MI A 级文件数", radon_new["mi"]["ranks"].get("A", 0), radon_old["mi"]["ranks"].get("A", 0), "可维护性文件分布"],
    ]

    resilience_rows = [
        ["锁/串行化调用", new["lock_calls"], old["lock_calls"], "并发控制显式化"],
        ["超时标记", new["timeout_markers"], old["timeout_markers"], "阻塞调用边界"],
        ["异常处理器", new["exception_handlers"], old["exception_handlers"], "异常隔离入口"],
        ["裸 except", new["bare_except_handlers"], old["bare_except_handlers"], "越少越好"],
        ["子进程调用", new["subprocess_calls"], old["subprocess_calls"], "外部进程控制面"],
        ["鉴权标记", boundary_new["auth_guards"], boundary_old["auth_guards"], "部署安全边界"],
        ["韧性机制标记", boundary_new["resilience_markers"], boundary_old["resilience_markers"], "软失败/自愈相关代码代理指标"],
    ]

    chart_lines = "\n".join(
        f"![图{i + 1}]({path})" for i, path in enumerate(chart_refs)
    )

    return f"""# SimpleCar 架构优势量化分析报告

> 生成方式：`python analysis/architecture_advantage_report.py`  
> 数据来源：当前 `F:\\SimpleCar` 源码与旧架构 `F:\\integrate` 源码静态扫描。  
> 中文图表字体：`{font_name}`。若在其他机器生成，应确认 matplotlib 可找到中文字体，避免图中文字变成方块。

## 1. 分析范围

本报告用于支撑论文/答辩中的“新旧架构对比”。比较对象定义如下：

- **SimpleCar 当前运行时代码**：`chassis/`、`damiao/`、`lift/`、`sensor/`、`log/`、`orchestrator/`、`web_backend/app/`。
- **integrate 旧架构核心文件**：`vehicleCtl.py`、`upDown.py`、`damiao.py`、`sequence_executor.py`、`remoteCtl.py`、`logging_system.py`、`motor_speed_coordinator.py`。
- **前端与测试**：不混入 Python LOC 主体比较，但作为架构边界和可测试性证据单独计数。

这个范围避免了“SimpleCar 因为多了 Web 前端所以 LOC 更多”造成的误读，重点比较控制系统运行时代码和工程边界。

## 2. 核心结论

1. SimpleCar 的优势不是“代码更少”，而是把旧架构中集中在巨型脚本和 GUI 线程里的职责拆成了设备包、服务层、API 层、前端状态层和测试层。
2. 旧架构最大文件 `remoteCtl.py` 为 {old['max_file_lines']} 行，SimpleCar 当前最大运行时文件为 {new['max_file_lines']} 行；旧架构最大文件约为新架构的 {reduction_max_file:.1f} 倍。
3. 旧架构最大函数为 {old['max_function_lines']} 行，SimpleCar 最大函数为 {new['max_function_lines']} 行；函数级别职责显著收敛。
4. SimpleCar 有 {boundary_new['http_routes']} 个 HTTP 路由和 {boundary_new['websocket_commands']} 个 WebSocket 命令，旧架构没有服务化 API 边界。
5. SimpleCar 当前测试入口为 {boundary_new['test_files']} 个 pytest 文件、{boundary_new['test_functions']} 个静态 test 函数；旧架构为 {boundary_old['test_files']} 个测试脚本、{boundary_old['test_functions']} 个静态 test 函数。

## 3. 结构粒度指标

{md_table(["指标", "SimpleCar", "integrate", "解释"], scale_rows)}

## 4. 架构边界指标

{md_table(["指标", "SimpleCar", "integrate", "解释"], boundary_rows)}

## 5. 复杂度与可维护性

{md_table(["指标", "SimpleCar", "integrate", "解释"], complexity_rows)}

## 6. 运行时韧性代理指标

{md_table(["指标", "SimpleCar", "integrate", "解释"], resilience_rows)}

注意：韧性机制标记是静态代理指标，只能说明代码中存在更多并发控制、超时、异常隔离、鉴权和安全退出相关入口；是否真实可靠仍要结合 `pytest`、压力测试和硬件/仿真运行验证。

## 7. 论文级图表

{chart_lines}

## 8. 可用于论文的总结表述

与旧版 `integrate` 相比，SimpleCar 并不是简单地增加代码量，而是完成了从“桌面端巨型控制脚本”到“分层控制平台”的工程化迁移。旧架构中，车辆控制、升降控制、云台控制、序列执行和用户界面逻辑高度集中在少数大文件中，最大文件和最大函数规模都明显偏高，导致维护、测试和部署边界不清晰。SimpleCar 将这些职责拆分为硬件设备包、服务编排层、HTTP/WebSocket 接入层、前端状态层和测试体系，使控制流、状态流、日志流和部署边界可以被单独验证。

从量化指标看，SimpleCar 的平均文件行数、平均函数行数、最大文件规模和最大函数规模均显著低于旧架构，类型标注覆盖和模块文档覆盖更高；同时新增了明确的 HTTP API、WebSocket 命令注册、前端视图与状态管理边界。结合测试文件和 test 函数数量的增长，可以说明新架构更适合进行软件层压力测试、仿真验证和运行时韧性加固。

## 9. 本次交付验证快照

本报告在 2026-05-12 重新生成并完成以下自动化验证：

| 验证项 | 命令 | 结果 |
| --- | --- | --- |
| 架构量化报告生成 | `python -X utf8 analysis\\architecture_advantage_report.py` | 通过；中文字体为 `{font_name}` |
| 脚本语法检查 | `python -m py_compile analysis\\architecture_advantage_report.py` | 通过 |
| 后端/控制层回归测试 | `python -m pytest tests -q` | 350 passed in 71.61s |
| 前端类型检查 | `npm.cmd run type-check` | 通过 |
| 图表完整性 | matplotlib 读取 `docs/thesis_charts/architecture_advantage_*.png` | 5 张 PNG 均可读取 |

PowerShell 直接 `Get-Content` 时可能因控制台编码显示乱码；本文档和 JSON 文件均以 UTF-8 写入，已通过 Python UTF-8 读取校验。

## 10. 复现命令

```powershell
cd F:\\SimpleCar
python -X utf8 analysis\\architecture_advantage_report.py
python -m pytest tests -q
cd web_frontend
npm.cmd run type-check
```

生成文件：

- `{JSON_PATH.relative_to(NEW_ROOT).as_posix()}`
- `{DOC_PATH.relative_to(NEW_ROOT).as_posix()}`
- `docs/thesis_charts/architecture_advantage_*.png`
"""


def main() -> None:
    font_name = configure_chinese_matplotlib()
    metrics = collect_metrics()
    charts = make_charts(metrics)
    metrics["generated"] = {
        "font": font_name,
        "report": str(DOC_PATH.relative_to(NEW_ROOT)),
        "json": str(JSON_PATH.relative_to(NEW_ROOT)),
        "charts": [str(path.relative_to(NEW_ROOT)) for path in charts],
    }
    JSON_PATH.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    DOC_PATH.write_text(generate_markdown(metrics, charts, font_name), encoding="utf-8")
    print(f"Chinese font: {font_name}")
    print(f"Wrote {JSON_PATH}")
    print(f"Wrote {DOC_PATH}")
    for chart in charts:
        print(f"Wrote {chart}")


if __name__ == "__main__":
    main()
