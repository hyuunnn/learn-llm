#!/usr/bin/env python3
"""Run an offline coding-agent exercise with a scripted model and a disposable checkout."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import dataclass
from hashlib import sha256
import json
from multiprocessing import get_context
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Event


SOURCE = "order_total.py"
WRONG = "sum(unit_cents for unit_cents, quantity in lines)"
CORRECT = "sum(unit_cents * quantity for unit_cents, quantity in lines)"
WEAK = CORRECT + " if len(lines) == 1 else 0"
COLLABORATOR_NOTE = "# A collaborator documented the unit.\n"
STARTER = f'''def total_cents(lines):
    """Return the total in cents for (price in cents, quantity) pairs."""
    return {WRONG}
'''
TESTS = '''import unittest
from order_total import total_cents


class OrderTotalTest(unittest.TestCase):
    def test_single_unit(self):
        self.assertEqual(total_cents([(250, 1)]), 250)

    def test_quantity(self):
        self.assertEqual(total_cents([(250, 3)]), 750)
'''
CHECKER = '''
import json
import runpy
import sys

total = runpy.run_path(sys.argv[1])["total_cents"]
cases = json.loads(sys.argv[2])
failures = []
for label, rows, expected in cases:
    actual = total(rows)
    if actual != expected:
        failures.append({"case": label, "expected": expected, "actual": actual})
print(json.dumps(failures))
'''
EXERCISE = """# Order totals exercise

Fix the order total so that every line contributes its price times its quantity.
Keep the existing total_cents API and use integer cents. Update only order_total.py.

Run `python3 -m unittest discover` before and after the edit.
Also check multiple lines, an empty order, and a line with zero quantity.
"""
TOOLS = {
    "read_source": {"path": str},
    "run_public_tests": {},
    "apply_edit": {"path": str, "expected_revision": str, "before": str, "after": str, "key": str},
}
CASES = ("normal", "bad_args", "timeout_before", "timeout_after", "stale", "denied", "weak_tests", "budget")


def make_workspace(path):
    path.mkdir()
    (path / SOURCE).write_text(STARTER, encoding="utf-8")
    (path / "test_order_total.py").write_text(TESTS, encoding="utf-8")
    (path / "TASK.md").write_text(EXERCISE, encoding="utf-8")


def revision(source):
    return sha256(source.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Result:
    status: str
    data: dict


class Workspace:
    def __init__(self, root, scenario):
        self.root = root
        self.source = root / SOURCE
        self.scenario = scenario
        self.writes = 0
        self.journal = {}
        self.interrupted = False
        self.replayed = False

    def content(self):
        return self.source.read_text(encoding="utf-8")

    def public_tests(self):
        process = subprocess.run(
            [sys.executable, "-I", "-B", "-m", "unittest", "discover"],
            cwd=self.root, capture_output=True, text=True, timeout=5,
        )
        return Result("pass" if process.returncode == 0 else "tests_failed",
                      {"exit_code": process.returncode, "summary": process.stderr.strip()})

    def grade(self):
        cases = [
            ("quantity", [[250, 3]], 750),
            ("multiple_lines", [[250, 3], [80, 2]], 910),
            ("empty_order", [], 0),
            ("zero_quantity", [[250, 0], [80, 1]], 80),
        ]
        process = subprocess.run(
            [sys.executable, "-I", "-B", "-S", "-c", CHECKER, str(self.source), json.dumps(cases)],
            capture_output=True, text=True, timeout=5, check=True,
        )
        failures = json.loads(process.stdout)
        if (self.root / "test_order_total.py").read_text(encoding="utf-8") != TESTS:
            failures.append({"case": "unchanged_tests"})
        if self.scenario == "stale" and COLLABORATOR_NOTE not in self.content():
            failures.append({"case": "preserve_collaborator_edit"})
        return failures

    def execute(self, command):
        # Use restricted tools and validate their inputs again in the host.
        name = command.get("name")
        args = command.get("args")
        shape = TOOLS.get(name) if isinstance(name, str) else None
        if shape is None or not isinstance(args, dict) or args.keys() != shape.keys():
            return Result("invalid_args", {"message": "tool name or fields do not match"})
        if any(type(args[key]) is not kind for key, kind in shape.items()):
            return Result("invalid_args", {"message": "argument type does not match"})
        if "path" in args and args["path"] != SOURCE:
            return Result("denied", {"message": "path outside the exercise tool scope"})
        if name == "read_source":
            source = self.content()
            return Result("ok", {"revision": revision(source), "source": source})
        if name == "run_public_tests":
            return self.public_tests()
        if self.scenario == "denied":
            return Result("denied", {"message": "edit approval was declined"})
        return self.edit(args)

    def edit(self, args):
        fingerprint = json.dumps(args, sort_keys=True)
        previous = self.journal.get(args["key"])
        if previous is not None:
            original, receipt = previous
            if original != fingerprint:
                return Result("key_conflict", {"message": "same key with a different payload"})
            self.replayed = True
            return receipt
        if args["before"] != WRONG or args["after"] not in (CORRECT, WEAK):
            return Result("denied", {"message": "edit outside the exercise patch scope"})
        if not self.interrupted:
            self.interrupted = True
            if self.scenario == "timeout_before":
                return Result("unknown", {"message": "transport timeout"})
            if self.scenario == "stale":
                self.source.write_text(COLLABORATOR_NOTE + self.content(), encoding="utf-8")
        current = self.content()
        if revision(current) != args["expected_revision"] or current.count(args["before"]) != 1:
            return Result("stale", {"message": "read the latest revision"})
        edited = current.replace(args["before"], args["after"], 1)
        replacement = self.root / ".order_total.pending"
        replacement.write_text(edited, encoding="utf-8")
        replacement.replace(self.source)
        self.writes += 1
        receipt = Result("ok", {"revision": revision(edited), "write_number": self.writes})
        self.journal[args["key"]] = (fingerprint, receipt)
        if self.scenario == "timeout_after":
            return Result("unknown", {"message": "transport timeout"})
        return receipt


def call(name, **args):
    return {"name": name, "args": args}


class ScriptedModel:
    """Choose a next tool from the previous result, without any network calls."""
    def __init__(self, scenario):
        self.scenario = scenario
        self.source_revision = None
        self.baseline_seen = False

    def next_call(self, previous, result):
        if previous is None:
            return call("read_source", path=SOURCE)
        if result.status == "denied":
            return None
        name = previous["name"]
        if name == "read_source":
            self.source_revision = result.data["revision"]
            if self.baseline_seen:
                return self.edit_call()
            return call("run_public_tests")
        if name == "run_public_tests":
            if self.baseline_seen:
                return None
            self.baseline_seen = True
            return self.edit_call(bad_args=self.scenario == "bad_args")
        if result.status == "invalid_args":
            return self.edit_call()
        if result.status == "stale":
            return call("read_source", path=SOURCE)
        if result.status == "unknown":
            return previous
        return call("run_public_tests")

    def edit_call(self, bad_args=False):
        return call("apply_edit", path=SOURCE,
                    expected_revision=0 if bad_args else self.source_revision,
                    before=WRONG, after=WEAK if self.scenario == "weak_tests" else CORRECT,
                    key="quantity-fix")


def run(scenario, max_calls):
    with TemporaryDirectory(prefix="coding-agent-lab-") as location:
        root = Path(location) / "checkout"
        make_workspace(root)
        workspace = Workspace(root, scenario)
        model = ScriptedModel(scenario)
        steps = []
        verified_revision = None
        command = model.next_call(None, None)
        while command is not None and len(steps) < max_calls:
            result = workspace.execute(command)
            step = len(steps) + 1
            steps.append({
                "call_id": f"call_{step}",
                "tool": command["name"],
                "status": result.status,
                "observation": {key: value for key, value in result.data.items() if key != "source"},
            })
            if command["name"] == "run_public_tests" and result.status == "pass":
                verified_revision = revision(workspace.content())
            command = model.next_call(command, result)
        outcome_checks = workspace.grade()
        if command is not None:
            outcome = "budget"
        elif result.status == "denied":
            outcome = "denied"
        elif verified_revision != revision(workspace.content()) or outcome_checks:
            outcome = "unverified"
        else:
            outcome = "verified"
        return {
            "scenario": scenario, "result": outcome, "tool_calls": len(steps),
            "writes": workspace.writes, "replayed": workspace.replayed,
            "public_post_edit_pass": bool(workspace.writes and verified_revision == revision(workspace.content())),
            "failed_outcome_checks": [failure["case"] for failure in outcome_checks],
            "steps": steps,
        }


def verify_parallel_order():
    """Replay a controlled edit/test race with the test observing the earlier file."""
    with TemporaryDirectory(prefix="coding-agent-order-") as location:
        root = Path(location) / "checkout"
        make_workspace(root)
        workspace = Workspace(root, "normal")
        workspace.source.write_text(STARTER.replace(WRONG, CORRECT), encoding="utf-8")
        test_finished = Event()
        execution_order = []

        def edit():
            if not test_finished.wait(timeout=10):
                raise TimeoutError("the controlled test did not finish before the edit")
            workspace.source.write_text(STARTER, encoding="utf-8")
            execution_order.append("edit")
            return revision(workspace.content())

        def test():
            try:
                tested_revision = revision(workspace.content())
                status = workspace.public_tests().status
                execution_order.append("test")
                return status, tested_revision
            finally:
                test_finished.set()

        with ThreadPoolExecutor(max_workers=2) as pool:
            calls = {"edit": pool.submit(edit), "test": pool.submit(test)}
            results = {name: future.result() for name, future in calls.items()}

        test_status, tested_revision = results["test"]
        final_revision = results["edit"]

        return {
            "call_order": list(calls),
            "fixture_execution_order": execution_order,
            "result_delivery_order": list(results),
            "test_status": test_status,
            "tested_revision": tested_revision,
            "final_revision": final_revision,
            "verified": test_status == "pass" and tested_revision == final_revision,
            "test_on_final_revision": workspace.public_tests().status,
        }


def add_credits(database, operation_id, amount, crash_at=None):
    with closing(sqlite3.connect(database)) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            receipt = connection.execute(
                "SELECT amount, balance FROM receipts WHERE operation_id = ?", (operation_id,)
            ).fetchone()
            if receipt is not None:
                saved_amount, saved_balance = receipt
                if saved_amount != amount:
                    return {"status": "conflict"}
                return {"status": "success", "replayed": True, "receipt_balance": saved_balance}

            connection.execute("UPDATE account SET balance = balance + ? WHERE id = 1", (amount,))
            balance = connection.execute("SELECT balance FROM account WHERE id = 1").fetchone()[0]
            connection.execute(
                "INSERT INTO receipts VALUES (?, ?, ?)", (operation_id, amount, balance)
            )
            if crash_at == "before_commit":
                os._exit(23)
        if crash_at == "after_commit":
            os._exit(23)
        return {"status": "success", "replayed": False, "receipt_balance": balance}


def read_ledger(database):
    with closing(sqlite3.connect(database)) as connection:
        balance = connection.execute("SELECT balance FROM account WHERE id = 1").fetchone()[0]
        receipt_count = connection.execute("SELECT COUNT(*) FROM receipts").fetchone()[0]
    return {"balance": balance, "receipt_count": receipt_count}


def verify_durable_retries():
    with TemporaryDirectory(prefix="agent-ledger-") as directory:
        for crash_at in ("before_commit", "after_commit"):
            database = Path(directory) / f"{crash_at}.sqlite3"
            with closing(sqlite3.connect(database)) as connection, connection:
                connection.executescript("""
                    CREATE TABLE account (id INTEGER PRIMARY KEY CHECK (id = 1), balance INTEGER NOT NULL);
                    INSERT INTO account VALUES (1, 500);
                    CREATE TABLE receipts (
                        operation_id TEXT PRIMARY KEY, amount INTEGER NOT NULL, balance INTEGER NOT NULL
                    );
                """)

            operation_id = "grant-01"
            worker = get_context("spawn").Process(
                target=add_credits, args=(database, operation_id, 250, crash_at)
            )
            worker.start()
            worker.join(10)
            if worker.is_alive():
                worker.kill()
                worker.join()
            if worker.exitcode != 23:
                raise RuntimeError(f"worker did not reach {crash_at}: exitcode={worker.exitcode}")
            worker.close()

            yield {
                "crash_at": crash_at,
                "after_restart": read_ledger(database),
                "retry": add_credits(database, operation_id, 250),
                "same_key_other_amount": add_credits(database, operation_id, 300),
                "final": read_ledger(database),
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--scenario", choices=CASES, default="normal")
    group.add_argument("--all", action="store_true", help="execute all lab scenarios")
    group.add_argument("--verify-order", action="store_true", help="replay the edit/test ordering experiment")
    group.add_argument("--durable", action="store_true", help="verify SQLite state after a worker crash")
    group.add_argument("--export", type=Path, metavar="NEW_DIRECTORY",
                       help="materialize only the starter exercise in a new directory")
    parser.add_argument("--max-calls", type=int, help="override the scenario's tool-call budget")
    args = parser.parse_args()
    if args.max_calls is not None and args.max_calls < 1:
        parser.error("--max-calls must be positive")
    if args.export is not None:
        try:
            make_workspace(args.export)
        except OSError as error:
            parser.exit(2, f"Could not create the workspace: {error}\n")
        print(f"Starter created at {args.export}")
        return
    if args.verify_order:
        print(json.dumps(verify_parallel_order(), ensure_ascii=False))
        return
    if args.durable:
        for result in verify_durable_retries():
            print(json.dumps(result, ensure_ascii=False))
        return
    scenarios = CASES if args.all else (args.scenario,)
    for scenario in scenarios:
        budget = args.max_calls if args.max_calls is not None else (3 if scenario == "budget" else 10)
        print(json.dumps(run(scenario, budget), ensure_ascii=False))


if __name__ == "__main__":
    main()
