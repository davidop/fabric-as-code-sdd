"""Puerta de validación: ¿el repositorio cumple lo que dice la especificación?

Uso: python scripts/sdd/validate_spec.py
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

from contract import ITEM_ROOT, ROOT, SPEC_DIR, load_solution

REQUIREMENT = r"(?:RF|RNF)-\d{2}"
GUID = re.compile(r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b", re.IGNORECASE)
# Fabric usa este valor para decir "el workspace actual".
CURRENT_WORKSPACE = "00000000-0000-0000-0000-000000000000"


def check_traceability(spec: str, tasks: str, solution: dict, root: Path = ROOT) -> list[str]:
    """Cada requisito tiene un ID único y una tarea, y toda tarea apunta a un artefacto que existe."""
    ids = re.findall(rf"^\| ({REQUIREMENT}) \|", spec, re.MULTILINE)
    defined = set(ids)
    errors = [f"{req}: el ID se repite en spec.md ({count} veces)" for req, count in sorted(Counter(ids).items()) if count > 1]
    covered: set[str] = set()

    for line in tasks.splitlines():
        match = re.match(r"- \[[ x]\] (T\d{2}) \((.*?)\): .* → `(.+?)`", line)
        if not match:
            continue
        task, refs, artifact = match.groups()
        covered.update(re.findall(REQUIREMENT, refs))
        if not (root / artifact).exists():
            errors.append(f"{task}: no existe el artefacto {artifact}")

    in_contract = {req for item in solution["items"] for req in item["requirements"]}
    errors += [f"{req}: requisito sin tarea que lo cubra" for req in sorted(defined - covered)]
    errors += [f"{req}: se usa en tasks.md o solution.yml, pero no está en spec.md"
               for req in sorted((covered | in_contract) - defined)]
    return errors


def check_items(solution: dict, item_root: Path = ITEM_ROOT) -> list[str]:
    """Los ítems de fabric-src son exactamente los declarados en el contrato."""
    errors = []
    declared = {f"{item['name']}.{item['type']}" for item in solution["items"]}
    present = {folder.name for folder in item_root.iterdir() if folder.is_dir()}

    errors += [f"{name}: declarado en solution.yml, pero no está en {item_root.name}/" for name in sorted(declared - present)]
    errors += [f"{name}: está en {item_root.name}/, pero no en solution.yml" for name in sorted(present - declared)]

    for name in sorted(declared & present):
        platform = item_root / name / ".platform"
        if not platform.exists():
            errors.append(f"{name}: falta .platform")
            continue
        metadata = json.loads(platform.read_text(encoding="utf-8"))["metadata"]
        if f"{metadata['displayName']}.{metadata['type']}" != name:
            errors.append(f"{name}: .platform describe {metadata['displayName']}.{metadata['type']}")
    return errors


def check_no_environment_ids(item_root: Path = ITEM_ROOT) -> list[str]:
    """RNF-02: los únicos GUIDs permitidos son los logicalId del repositorio."""
    allowed = {CURRENT_WORKSPACE}
    for platform in item_root.glob("*/.platform"):
        allowed.add(json.loads(platform.read_text(encoding="utf-8"))["config"]["logicalId"].lower())

    errors = []
    for path in sorted(p for p in item_root.rglob("*") if p.is_file()):
        for guid in sorted(set(GUID.findall(path.read_text(encoding="utf-8")))):
            if guid.lower() not in allowed:
                errors.append(f"{path.relative_to(item_root).as_posix()}: ID de entorno {guid}")
    return errors


def check_parameters(solution: dict, parameter_file: Path = ITEM_ROOT / "parameter.yml") -> list[str]:
    """Cada regla de parameter.yml cubre todos los entornos de la especificación."""
    rules = yaml.safe_load(parameter_file.read_text(encoding="utf-8"))["find_replace"]
    expected = set(solution["environments"])
    return [
        f"parameter.yml: la regla {rule['find_value']!r} no cubre {', '.join(sorted(expected - set(rule['replace_value'])))}"
        for rule in rules
        if expected - set(rule["replace_value"])
    ]


def run_checks() -> dict[str, list[str]]:
    solution = load_solution()
    spec = (SPEC_DIR / "spec.md").read_text(encoding="utf-8")
    tasks = (SPEC_DIR / "tasks.md").read_text(encoding="utf-8")
    return {
        "Trazabilidad requisito → tarea → artefacto": check_traceability(spec, tasks, solution),
        "Ítems declarados = ítems en el repositorio": check_items(solution),
        "Sin IDs de entorno en las definiciones": check_no_environment_ids(),
        "Parámetros para todos los entornos": check_parameters(solution),
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    results = run_checks()
    for name, errors in results.items():
        print(f"[{'ERROR' if errors else 'OK'}] {name}")
        for error in errors:
            print(f"        {error}")
    failed = any(results.values())
    print("\nEl repositorio NO cumple la especificación." if failed else "\nEl repositorio cumple la especificación.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
