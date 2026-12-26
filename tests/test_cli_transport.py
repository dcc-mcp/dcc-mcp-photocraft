"""Tests for the headless ``photocraft-cli`` transport.

These use a stub binary instead of a real PhotoCraft install, so they run in CI
without Rust and without the app. What they pin down is the contract on this
side of the process boundary: argument construction, exit-code handling, and
JSON parsing.
"""

from __future__ import annotations

import json
import shlex
import stat
import sys
from pathlib import Path

import pytest

from dcc_mcp_photocraft.cli_transport import CliError, CliNotFound, CliTransport


def _write_stub(tmp_path: Path, lines: list[str]) -> Path:
    """Write an executable stub that prints ``lines`` to stdout, one per line.

    Lines are taken literally rather than as shell syntax so the same fixture
    works on Windows, where the stub is a batch file, and on POSIX, where it is
    a shell script.
    """
    if sys.platform == "win32":
        path = tmp_path / "photocraft-cli.bat"
        body = "@echo off\r\n" + "".join(f"echo {line}\r\n" for line in lines)
        path.write_text(body, encoding="utf-8")
    else:
        path = tmp_path / "photocraft-cli"
        body = "#!/bin/sh\n" + "".join(f"printf '%s\\n' {shlex.quote(line)}\n" for line in lines)
        path.write_text(body, encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


def _echo_stub(tmp_path: Path, payload: str) -> Path:
    """A stub that prints one fixed line, ignoring its arguments."""
    return _write_stub(tmp_path, [payload])


def test_missing_binary_raises_not_found(tmp_path):
    with pytest.raises(CliNotFound):
        CliTransport(tmp_path / "does-not-exist")


def test_commands_parses_json_array(tmp_path):
    stub = _echo_stub(tmp_path, '[{"id":"file.new"},{"id":"layer.new.layer"}]')

    assert CliTransport(stub).commands() == [{"id": "file.new"}, {"id": "layer.new.layer"}]


def test_commands_parses_object_with_commands_key(tmp_path):
    stub = _echo_stub(tmp_path, '{"commands":[{"id":"file.open"}]}')

    assert CliTransport(stub).commands() == [{"id": "file.open"}]


def test_commands_tolerates_an_unexpected_shape(tmp_path):
    """An unrecognised payload yields an empty table rather than a crash."""
    stub = _echo_stub(tmp_path, '{"unexpected":true}')

    assert CliTransport(stub).commands() == []


def test_non_zero_exit_is_reported(tmp_path):
    if sys.platform == "win32":
        path = tmp_path / "photocraft-cli.bat"
        path.write_text("@echo off\r\necho boom 1>&2\r\nexit /b 3\r\n", encoding="utf-8")
    else:
        path = tmp_path / "photocraft-cli"
        path.write_text("#!/bin/sh\necho boom >&2\nexit 3\n", encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IXUSR)

    with pytest.raises(CliError, match="exit 3"):
        CliTransport(path).run(["info", "x.pcraft"])


def test_empty_output_raises(tmp_path):
    stub = _echo_stub(tmp_path, "")

    with pytest.raises(CliError, match="no JSON|no output"):
        CliTransport(stub).commands()


def test_authority_flags_are_serve_local_and_catalog_is_unscoped(tmp_path, monkeypatch):
    import subprocess

    captured = []

    def fake_run(command, **kwargs):
        captured.append((list(command), kwargs.get("input")))
        out = '{"id":1,"ok":true,"result":[]}' if "serve" in command else "[]"
        return subprocess.CompletedProcess(command, 0, stdout=out, stderr="")

    monkeypatch.setattr("subprocess.run", fake_run)
    stub = tmp_path / "photocraft-cli"
    stub.touch()
    transport = CliTransport(stub, read_root="/in", write_root="/out")
    assert transport.commands() == []
    assert captured[-1][0] == [str(stub), "commands", "--json"]
    assert transport.methods() == []
    assert captured[-1][0] == [str(stub), "serve", "--automation-read-root", "/in", "--automation-write-root", "/out"]


def test_run_command_uses_scoped_serve_not_unrestricted_one_shot(tmp_path, monkeypatch):
    seen = []
    stub = tmp_path / "photocraft-cli"
    stub.touch()

    def batch(self, steps):
        seen.extend(steps)
        return [{}, {"created": True}]

    monkeypatch.setattr(CliTransport, "_checked_batch", batch)
    assert CliTransport(stub).run_command("file.new", {"width": 800}) == {"created": True}
    assert seen == [
        {"method": "doc.new", "params": {}},
        {"method": "engine.execute", "params": {"command": "file.new", "params": {"width": 800}}},
    ]


def test_methods_posts_a_json_lines_request_to_serve(tmp_path, monkeypatch):
    """``serve`` is a session, so the request goes to stdin, not argv."""
    import subprocess

    captured: dict[str, object] = {}

    def fake_run(command, **kwargs):
        captured["command"] = list(command)
        captured["stdin"] = kwargs.get("input")
        return subprocess.CompletedProcess(
            command,
            0,
            stdout='{"id":1,"ok":true,"result":["engine.execute","doc.open","methods"]}',
            stderr="",
        )

    monkeypatch.setattr("subprocess.run", fake_run)
    stub = tmp_path / "photocraft-cli"
    stub.write_text("", encoding="utf-8")

    methods = CliTransport(stub).methods()

    assert methods == ["engine.execute", "doc.open", "methods"]
    assert "serve" in captured["command"]
    # The request is written to the process's stdin as one JSON line.
    assert json.loads(captured["stdin"])["method"] == "methods"


def test_methods_reports_an_error_reply(tmp_path, monkeypatch):
    """``serve`` reports failures with ok=false, like the control channel."""
    import subprocess

    def fake_run(command, **kwargs):
        return subprocess.CompletedProcess(command, 0, stdout='{"id":1,"ok":false,"error":"unknown method"}', stderr="")

    monkeypatch.setattr("subprocess.run", fake_run)
    stub = tmp_path / "photocraft-cli"
    stub.write_text("", encoding="utf-8")

    with pytest.raises(CliError, match="unknown method"):
        CliTransport(stub).methods()


def test_methods_detects_an_id_mismatch(tmp_path, monkeypatch):
    import subprocess

    def fake_run(command, **kwargs):
        return subprocess.CompletedProcess(command, 0, stdout='{"id":99,"ok":true,"result":[]}', stderr="")

    monkeypatch.setattr("subprocess.run", fake_run)
    stub = tmp_path / "photocraft-cli"
    stub.write_text("", encoding="utf-8")

    with pytest.raises(CliError, match="does not match"):
        CliTransport(stub).methods()


def test_json_is_recovered_from_surrounding_output(tmp_path):
    """Upstream writes progress lines around the payload in some subcommands."""
    stub = _write_stub(tmp_path, ["loading catalog...", '{"commands": [{"id": "file.new"}]}'])

    assert CliTransport(stub).commands() == [{"id": "file.new"}]


def test_timeout_reports_the_bound_that_applied(tmp_path, monkeypatch):
    """A per-call override replaces the default, and the message must say so."""
    import subprocess

    def timed_out(command, **kwargs):
        raise subprocess.TimeoutExpired(command, kwargs.get("timeout"))

    monkeypatch.setattr("subprocess.run", timed_out)
    stub = tmp_path / "photocraft-cli"
    stub.write_text("", encoding="utf-8")

    with pytest.raises(CliError, match="timed out after 5.0s"):
        CliTransport(stub).run(["commands"], timeout_secs=5.0)


def test_serve_reports_a_non_zero_exit(tmp_path, monkeypatch):
    import subprocess

    def failing(command, **kwargs):
        return subprocess.CompletedProcess(command, 1, stdout="", stderr="boom")

    monkeypatch.setattr("subprocess.run", failing)
    stub = tmp_path / "photocraft-cli"
    stub.write_text("", encoding="utf-8")

    with pytest.raises(CliError, match="exit 1"):
        CliTransport(stub).methods()


def test_info_requires_read_authority_and_checks_every_native_step(tmp_path, monkeypatch):
    stub = tmp_path / "photocraft-cli"
    stub.touch()
    with pytest.raises(CliError, match="READ_ROOT"):
        CliTransport(stub).info("x.pcraft")
    seen = []

    def reply(self, request):
        seen.append(request)
        return {
            "failed": 0,
            "completed": 3,
            "results": [
                {"ok": True, "result": {"index": 0}},
                {"ok": True, "result": {"width": 10, "layers": []}},
                {"ok": True, "result": {}},
            ],
        }

    monkeypatch.setattr(CliTransport, "_serve_lines", reply)
    transport = CliTransport(stub, read_root=tmp_path)
    assert transport.info("original.pcraft")["width"] == 10
    assert [step["method"] for step in seen[-1]["params"]["steps"]] == ["doc.open", "doc.inspect", "doc.close"]
    for bad in [
        {"failed": 1, "completed": 1, "results": [{"ok": False}]},
        {"failed": 0, "completed": 3, "results": [{"ok": True}]},
        {"failed": 0, "completed": 3, "results": [{"ok": True}, {"ok": False}, {"ok": True}]},
    ]:
        monkeypatch.setattr(CliTransport, "_serve_lines", lambda self, request, value=bad: value)
        with pytest.raises(CliError, match="failed or incomplete"):
            transport.info("original.pcraft")


@pytest.mark.parametrize(
    "args",
    [
        ["commands", "--json", "--automation-read-root", "/in"],
        ["info", "a.pcraft", "--automation-read-root=/in"],
        ["run", "--automation-write-root", "/out"],
        ["run", "--automation-write-root=/out"],
    ],
)
def test_one_shot_run_rejects_automation_root_flags(tmp_path, monkeypatch, args):
    """RFC-0015 / upstream CLI: root flags belong after serve or mcp only."""
    import subprocess

    def forbidden(*a, **k):
        pytest.fail("one-shot run must reject automation root flags before spawning")

    monkeypatch.setattr(subprocess, "run", forbidden)
    stub = tmp_path / "photocraft-cli"
    stub.touch()

    with pytest.raises(CliError, match="only valid for headless"):
        CliTransport(stub).run(args)


@pytest.mark.parametrize(
    "read_root, write_root, expected",
    [
        (None, None, []),
        ("/in", None, ["--automation-read-root", "/in"]),
        (None, "/out", ["--automation-write-root", "/out"]),
        ("/in", "/out", ["--automation-read-root", "/in", "--automation-write-root", "/out"]),
        ("", "", []),
    ],
)
def test_authority_args_are_independent_and_single_write_root(tmp_path, read_root, write_root, expected):
    stub = tmp_path / "photocraft-cli"
    stub.touch()

    args = CliTransport(stub, read_root=read_root, write_root=write_root)._authority_args()

    assert args == expected
    assert args.count("--automation-write-root") <= 1


def test_runtime_qualification_receipt_structure():
    """Verify the checked-in qualification receipt is valid JSON with required sections."""
    receipt_path = Path(__file__).resolve().parents[1] / "docs" / "runtime-qualification.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    required_keys = {
        "schema_version",
        "adapter",
        "qualified_upstream",
        "runtime_discovery",
        "rfc0052_headless_coverage",
        "confinement_audit",
        "verification_matrix",
        "promotion_readiness",
    }
    assert required_keys <= set(receipt)
    coverage = receipt["rfc0052_headless_coverage"]
    breakdown = coverage["no_breakdown"]
    assert coverage["no"] == breakdown["window"] + breakdown["os"] + breakdown["engine_gap"]
    assert receipt["verification_matrix"]["desktop_gui_control_channel"]["status"] == "unqualified"
    assert receipt["verification_matrix"]["web_wasm"]["status"] == "unqualified"
