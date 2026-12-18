import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "sdd"))

import smoke_test  # noqa: E402
import validate_spec  # noqa: E402

SOLUTION = {
    "environments": {"dev": {"workspace": "ws-dev"}, "test": {"workspace": "ws-test"}},
    "items": [{"name": "lh", "type": "Lakehouse", "requirements": ["RF-01"]}],
    "seed": {"lakehouse": "lh", "source": "data/raw/sales.csv", "target": "Files/raw"},
    "verify": {"run": "nb.Notebook", "tables": ["Tables/dbo/gold"]},
}
LOGICAL_ID = "8cfbf1bb-b082-b20b-45a7-a9b8661b6c11"


def make_item(root: Path, name: str = "lh", extra: str = "") -> None:
    folder = root / f"{name}.Lakehouse"
    folder.mkdir()
    platform = {"metadata": {"type": "Lakehouse", "displayName": name}, "config": {"logicalId": LOGICAL_ID}}
    (folder / ".platform").write_text(json.dumps(platform), encoding="utf-8")
    (folder / "content.json").write_text(extra, encoding="utf-8")


def test_repository_meets_the_spec():
    assert {name: errors for name, errors in validate_spec.run_checks().items() if errors} == {}


def test_requirement_without_task_is_rejected(tmp_path):
    (tmp_path / "a.tf").touch()
    errors = validate_spec.check_traceability("| RF-01 | x |\n| RF-02 | y |", "- [x] T01 (RF-01): x → `a.tf`", SOLUTION, tmp_path)
    assert errors == ["RF-02: requisito sin tarea que lo cubra"]


def test_task_without_artifact_is_rejected(tmp_path):
    errors = validate_spec.check_traceability("| RF-01 | x |", "- [x] T01 (RF-01): x → `missing.tf`", SOLUTION, tmp_path)
    assert errors == ["T01: no existe el artefacto missing.tf"]


def test_duplicate_requirement_id_is_rejected(tmp_path):
    (tmp_path / "a.tf").touch()
    errors = validate_spec.check_traceability("| RF-01 | x |\n| RF-01 | y |", "- [x] T01 (RF-01): x → `a.tf`", SOLUTION, tmp_path)
    assert errors == ["RF-01: el ID se repite en spec.md (2 veces)"]


def test_undeclared_item_is_rejected(tmp_path):
    make_item(tmp_path)
    make_item(tmp_path, "hecho_con_clics")
    assert validate_spec.check_items(SOLUTION, tmp_path) == ["hecho_con_clics.Lakehouse: está en " + tmp_path.name + "/, pero no en solution.yml"]


def test_environment_id_is_rejected_but_logical_id_is_allowed(tmp_path):
    make_item(tmp_path, extra=LOGICAL_ID)
    assert validate_spec.check_no_environment_ids(tmp_path) == []
    make_item(tmp_path, "otro", extra="aaaaaaaa-1111-2222-3333-bbbbbbbbbbbb")
    assert len(validate_spec.check_no_environment_ids(tmp_path)) == 1


def test_parameter_rule_must_cover_every_environment(tmp_path):
    rules = tmp_path / "parameter.yml"
    rules.write_text("find_replace:\n  - find_value: x\n    replace_value: {dev: a}\n", encoding="utf-8")
    assert validate_spec.check_parameters(SOLUTION, rules) == ["parameter.yml: la regla 'x' no cubre test"]


def test_smoke_test_targets_the_workspace_of_the_environment():
    steps = smoke_test.build_steps(SOLUTION, "test")
    assert all("ws-test.Workspace" in " ".join(command) for _, command in steps)


def test_smoke_test_does_not_trust_the_exit_code_alone():
    assert not smoke_test.run_step("existe", ["exists", "x"], fab=lambda _: (0, "* false"))
    assert not smoke_test.run_step("job", ["job", "run", "x"], fab=lambda _: (0, "finished with status: Cancelled"))
    assert smoke_test.run_step("existe", ["exists", "x"], fab=lambda _: (0, "* true"))


def test_smoke_test_can_be_repeated():
    calls = []

    def fab(command):
        calls.append(command[0])
        return 0, "* true"

    assert smoke_test.run_step("carpeta", ["mkdir", "x"], fab=fab)
    assert calls == ["exists"]
