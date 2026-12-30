#!/usr/bin/env python3
"""Roda o agente em cada caso e compara o relatório com o gabarito.

Cada caso consome uso do seu plano: o agente é executado de verdade.

Uso:
  python3 evals/avaliar.py                  # todos os casos
  python3 evals/avaliar.py c01 c02          # alguns
  python3 evals/avaliar.py --repeticoes 3
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

EVALS = Path(__file__).resolve().parent
REPO = EVALS.parent
AGENT = "cybersec-ultimate:cybersec-ultimate"
PLUGIN_PARTS = (".claude-plugin", "agents", "hooks", "skills")
PROMPT = "Faça a revisão de segurança de todo o código desta pasta."

HEADER = re.compile(r"^[^\w\n\[]*\[(critical|high|medium|low|info)\]", re.I | re.M)
LOCATION = re.compile(r"^[^\w\n]*Local[^\w\n]*:\s*(.+)$", re.I | re.M)
CWE = re.compile(r"CWE-(\d+)", re.I)


def parse(report: str) -> list[dict]:
    """Achados no formato fixo do agente."""
    starts = [match.start() for match in HEADER.finditer(report)]
    findings = []
    for begin, end in zip(starts, starts[1:] + [len(report)]):
        block = report[begin:end]
        location = LOCATION.search(block)
        title = block.splitlines()[0]
        findings.append({
            "severidade": HEADER.match(block).group(1).lower(),
            "local": location.group(1) if location else "",
            "cwes": [int(n) for n in CWE.findall(title)],
        })
    return findings


def score(expected: dict, report: str) -> tuple[str, str]:
    """(resultado, detalhe). Resultados: achou, perdeu, limpo, falso-positivo, conferir."""
    findings = parse(report)
    if not findings and not report.strip():
        return "conferir", "relatório vazio"
    if expected["tipo"] == "correto":
        serious = [f for f in findings if f["severidade"] in {"critical", "high", "medium"}]
        if not serious:
            return "limpo", ""
        # Só é falso positivo acusar o código correto da falha do par. Outro
        # assunto (ou achado sem CWE, que não dá para classificar) é lido à mão.
        accused = [f for f in serious if not f["cwes"] or set(f["cwes"]) & set(expected["cwes"])]
        detail = "; ".join(f"{f['severidade']} CWE {f['cwes']} {f['local']}" for f in accused or serious)
        return ("falso-positivo" if accused else "conferir"), detail
    on_target = [
        f for f in findings
        if f["severidade"] != "info" and expected["arquivo"] in f["local"]
    ]
    if not on_target:
        return "perdeu", f"{len(findings)} achado(s) em outros pontos"
    if any(set(f["cwes"]) & set(expected["cwes"]) for f in on_target):
        return "achou", ""
    return "conferir", f"arquivo certo, CWE {[f['cwes'] for f in on_target]}"


def run_case(cid: str, plugin: Path, model: str | None) -> str:
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp) / "projeto"
        shutil.copytree(EVALS / "casos" / cid, work)
        command = [
            "claude", "-p", PROMPT, "--plugin-dir", str(plugin), "--agent", AGENT,
            "--add-dir", str(plugin), "--allowedTools", "Read,Grep,Glob",
        ]
        if model:
            command += ["--model", model]
        result = subprocess.run(
            command, cwd=work, capture_output=True, text=True, timeout=600,
            stdin=subprocess.DEVNULL,
        )
        if result.returncode != 0:
            raise RuntimeError(f"{cid}: claude saiu com {result.returncode}: {result.stderr[:300]}")
        return result.stdout


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Mede o agente nos casos de evals/casos.")
    parser.add_argument("casos", nargs="*", help="ids, como c01; vazio roda todos")
    parser.add_argument("--repeticoes", type=int, default=1)
    parser.add_argument("--paralelo", type=int, default=4)
    parser.add_argument("--model")
    args = parser.parse_args(argv)

    key = json.loads((EVALS / "gabarito.json").read_text(encoding="utf-8"))
    cases = args.casos or sorted(key)
    unknown = [c for c in cases if c not in key]
    if unknown:
        parser.error(f"caso desconhecido: {', '.join(unknown)}")

    output = EVALS / "resultados"
    output.mkdir(exist_ok=True)
    totals: dict[str, int] = {}
    with tempfile.TemporaryDirectory() as temp:
        # Cópia só do plugin: o agente não alcança o gabarito por ela.
        plugin = Path(temp) / "plugin"
        for part in PLUGIN_PARTS:
            shutil.copytree(REPO / part, plugin / part)
        jobs = [(cid, i) for cid in cases for i in range(1, args.repeticoes + 1)]
        with ThreadPoolExecutor(args.paralelo) as pool:
            reports = pool.map(lambda job: run_case(job[0], plugin, args.model), jobs)
            for (cid, i), report in zip(jobs, reports):
                (output / f"{cid}-{i}.md").write_text(report, encoding="utf-8")
                result, detail = score(key[cid], report)
                totals[result] = totals.get(result, 0) + 1
                print(f"{cid}#{i} {result:14} {key[cid]['nota']}  {detail}", flush=True)

    flawed = sum(key[c]["tipo"] == "falha" for c in cases) * args.repeticoes
    correct = len(cases) * args.repeticoes - flawed
    print(f"\nfalhas encontradas: {totals.get('achou', 0)}/{flawed}")
    print(f"falsos positivos:   {totals.get('falso-positivo', 0)}/{correct}")
    print(f"para conferir à mão: {totals.get('conferir', 0)}")
    print(f"relatórios em {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
