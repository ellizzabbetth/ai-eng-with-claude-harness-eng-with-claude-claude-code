
from __future__ import annotations

import ast
from pathlib import Path

PKG = Path(__file__).resolve().parents[1] / "claims_intake"
LOOP_PY = PKG / "loop.py"


def _parse(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def test_no_string_membership_against_text_in_loop() -> None:
    tree = _parse(LOOP_PY)
    offenders = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.Compare):
            continue

        if (
            any(isinstance(op, ast.In) for op in node.ops)
            and isinstance(node.left, ast.Constant)
            and isinstance(node.left.value, str)
        ):
            offenders.append(ast.unparse(node))

    assert not offenders, (
        "Do not use string membership against assistant text for loop control: "
        + "; ".join(offenders)
    )


def test_no_integer_literal_iteration_cap_in_loop() -> None:
    tree = _parse(LOOP_PY)
    offenders = []

    def is_integer_literal(node: ast.AST) -> bool:
        return (
            isinstance(node, ast.Constant)
            and isinstance(node.value, int)
            and not isinstance(node.value, bool)
        )

    for node in ast.walk(tree):
        if isinstance(node, ast.For):
            call = node.iter
            if (
                isinstance(call, ast.Call)
                and isinstance(call.func, ast.Name)
                and call.func.id == "range"
                and any(is_integer_literal(arg) for arg in call.args)
            ):
                offenders.append(ast.unparse(node))

        elif isinstance(node, ast.While):
            if isinstance(node.test, ast.Compare):
                if any(is_integer_literal(c) for c in node.test.comparators):
                    offenders.append(ast.unparse(node))

    assert not offenders, (
        "Do not use integer literals as iteration caps; use a Budget instead: "
        + "; ".join(offenders)
    )


def test_stop_reason_is_loop_control() -> None:
    tree = _parse(LOOP_PY)

    references = [
        node
        for node in ast.walk(tree)
        if (
            isinstance(node, ast.Name)
            and node.id == "stop_reason"
        )
        or (
            isinstance(node, ast.Attribute)
            and node.attr == "stop_reason"
        )
    ]

    assert references, "loop.py must reference stop_reason."

    qualifying_loops = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.While):
            continue

        body_text = "\n".join(ast.unparse(item) for item in node.body)

        if (
            "stop_reason" in body_text
            and ("return" in body_text or "raise" in body_text)
        ):
            qualifying_loops.append(node)

    assert qualifying_loops, (
        "A while loop must exit through return or raise based on stop_reason."
    )


def test_no_claim_type_equality_branching_in_package() -> None:
    offenders = []

    exempt = {"tools.py", "pricing.py", "__init__.py"}

    for path in PKG.rglob("*.py"):
        if path.name in exempt:
            continue

        tree = _parse(path)

        for node in ast.walk(tree):
            if not isinstance(node, ast.Compare):
                continue

            left = node.left

            is_claim_type = (
                isinstance(left, ast.Name)
                and left.id == "claim_type"
            ) or (
                isinstance(left, ast.Attribute)
                and left.attr == "claim_type"
            )

            if not is_claim_type:
                continue

            if not any(isinstance(op, ast.Eq) for op in node.ops):
                continue

            if any(
                isinstance(value, ast.Constant)
                and isinstance(value.value, str)
                for value in node.comparators
            ):
                offenders.append(
                    f"{path.name}:{node.lineno}: {ast.unparse(node)}"
                )

    assert not offenders, (
        "Move claim-type decisions into the model via tool calls. "
        "Python should not branch on claim_type equality:\n"
        + "\n".join(offenders)
    )
