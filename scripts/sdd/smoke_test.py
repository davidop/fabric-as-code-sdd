"""Comprueba un despliegue con Fabric CLI: sube datos, ejecuta el notebook y busca las tablas.

Uso:
    python scripts/sdd/smoke_test.py --environment test --dry-run
    python scripts/sdd/smoke_test.py --environment test

Requiere una sesión iniciada con `fab auth login`.
"""

from __future__ import annotations

import argparse
import subprocess
import sys

from contract import ROOT, load_solution, workspace_name


def build_steps(solution: dict, environment: str) -> list[tuple[str, list[str]]]:
    workspace = f"{workspace_name(solution, environment)}.Workspace"
    seed, verify = solution["seed"], solution["verify"]
    lakehouse = f"{workspace}/{seed['lakehouse']}.Lakehouse"
    file_name = seed["source"].rsplit("/", 1)[-1]

    steps = [("existe", ["exists", f"{workspace}/{item['name']}.{item['type']}"]) for item in solution["items"]]
    steps += [
        ("carpeta", ["mkdir", f"{lakehouse}/{seed['target']}"]),
        ("comando", ["cp", f"./{seed['source']}", f"{lakehouse}/{seed['target']}/{file_name}", "-f"]),
        ("job", ["job", "run", f"{workspace}/{verify['run']}", "--timeout", "900"]),
    ]
    steps += [("existe", ["exists", f"{lakehouse}/{table}"]) for table in verify["tables"]]
    return steps


def fab(command: list[str]) -> tuple[int, str]:
    result = subprocess.run(["fab", *command], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return result.returncode, (result.stdout + result.stderr).strip()


def run_step(kind: str, command: list[str], fab=fab) -> bool:
    # `fab mkdir` falla si la carpeta ya existe, y el smoke test tiene que poder repetirse.
    if kind == "carpeta":
        code, output = fab(["exists", command[1]])
        if code == 0 and "true" in output.lower():
            print("ya existe")
            return True

    code, output = fab(command)
    print(output)
    if code != 0:
        return False
    # El código de salida no basta: `fab exists` devuelve 0 aunque el elemento no exista,
    # y `fab job run` también devuelve 0 si el job se cancela.
    if kind == "existe":
        return "true" in output.lower()
    if kind == "job":
        return "completed" in output.lower()
    return True


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--environment", required=True, help="entorno definido en solution.yml")
    parser.add_argument("--dry-run", action="store_true", help="muestra los comandos sin ejecutarlos")
    args = parser.parse_args()

    for kind, command in build_steps(load_solution(), args.environment):
        print(f"$ fab {' '.join(command)}")
        if not args.dry_run and not run_step(kind, command):
            print("\nSmoke test: ERROR en el paso anterior.")
            return 1

    print("\nDRY RUN: no se ha llamado a Fabric." if args.dry_run else "\nSmoke test: OK. El despliegue cumple la especificación.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
