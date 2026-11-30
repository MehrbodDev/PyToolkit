from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest


@pytest.fixture
def toolkit(tmp_path, monkeypatch):
    """Import toolkit.py with its runtime folders isolated in a temporary cwd."""
    source = Path(__file__).with_name("toolkit.py")
    if not source.exists():
        pytest.skip("toolkit.py must be beside this test file.")

    monkeypatch.chdir(tmp_path)
    spec = importlib.util.spec_from_file_location("toolkit_under_test", source)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_version_and_menu(toolkit, capsys):
    assert toolkit.APP_VERSION == "1.1.0"
    toolkit.Application.show_menu()
    output = capsys.readouterr().out
    assert "Terminal Utility Suite v1.1.0" in output
    assert "24. Exit" in output


def test_file_size_format(toolkit):
    assert toolkit.FileSize.format_size(-1) == "Unknown"
    assert toolkit.FileSize.format_size(0) == "0.00 B"
    assert toolkit.FileSize.format_size(1024) == "1.00 KB"
    assert toolkit.FileSize.format_size(1024**2) == "1.00 MB"


def test_file_size_and_directory_size(toolkit, tmp_path):
    root = tmp_path / "folder"
    root.mkdir()
    file_path = root / "file.bin"
    file_path.write_bytes(b"abc")
    assert toolkit.FileSize.get_size(file_path) == 3
    assert toolkit.FileSize.get_size(root / "missing") is None
    assert toolkit.FileSize.directory_size(root) == 3


def test_system_information(toolkit):
    info = toolkit.SystemInfo.get_information()
    required = {
        "operating_system",
        "release",
        "version",
        "architecture",
        "python_version",
        "hostname",
        "current_directory",
        "timestamp",
    }
    assert required.issubset(info)
    assert info["current_directory"] == str(Path.cwd())


def test_file_analysis_and_invalid_paths(toolkit, tmp_path, capsys):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("one two\nthree", encoding="utf-8")

    toolkit.FileAnalyzer.analyze_file(file_path)
    output = capsys.readouterr().out
    assert "FILE ANALYSIS" in output and "Words" in output

    toolkit.FileAnalyzer.analyze_file(tmp_path / "missing.txt")
    assert "File does not exist" in capsys.readouterr().out

    toolkit.FileAnalyzer.analyze_file(tmp_path)
    assert "not a file" in capsys.readouterr().out.lower()


def test_directory_analysis_and_listing(toolkit, tmp_path, capsys):
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "sub").mkdir()

    toolkit.FileAnalyzer.analyze_directory(tmp_path)
    output = capsys.readouterr().out
    assert "DIRECTORY ANALYSIS" in output
    assert "Files" in output

    toolkit.FileAnalyzer.list_files(tmp_path)
    output = capsys.readouterr().out
    assert "FILE LIST" in output
    assert "a.txt" in output
    assert "sub" in output


def test_file_search(toolkit, tmp_path, capsys):
    (tmp_path / "needle.txt").write_text("x", encoding="utf-8")
    (tmp_path / "other.txt").write_text("x", encoding="utf-8")

    toolkit.FileSearch.search(tmp_path, "needle")
    assert "needle.txt" in capsys.readouterr().out

    toolkit.FileSearch.search(tmp_path, "")
    assert "cannot be empty" in capsys.readouterr().out.lower()

    toolkit.FileSearch.search(tmp_path / "nope", "x")
    assert "Directory not found" in capsys.readouterr().out


@pytest.mark.parametrize("algorithm", ["md5", "sha1", "sha256", "sha512"])
def test_hashes(toolkit, tmp_path, algorithm):
    file_path = tmp_path / "data.bin"
    content = b"hash verification content"
    file_path.write_bytes(content)

    expected = hashlib.new(algorithm, content).hexdigest()
    assert toolkit.HashTools.calculate_hash(file_path, algorithm) == expected


def test_hash_invalid_file_and_algorithm(toolkit, tmp_path):
    with pytest.raises(ValueError):
        toolkit.HashTools.calculate_hash(tmp_path / "missing")

    file_path = tmp_path / "file"
    file_path.write_text("x", encoding="utf-8")
    with pytest.raises(ValueError):
        toolkit.HashTools.calculate_hash(file_path, "invalid")


def test_duplicate_detector_reports_duplicates_without_deleting(
    toolkit, tmp_path, capsys
):
    first = tmp_path / "a.txt"
    second = tmp_path / "b.txt"
    first.write_bytes(b"same")
    second.write_bytes(b"same")

    toolkit.DuplicateDetector.scan(tmp_path)
    output = capsys.readouterr().out

    assert "DUPLICATE FILES" in output
    assert str(first) in output and str(second) in output
    assert first.exists() and second.exists()


def test_text_counts_and_frequency(toolkit):
    text = "Hello world!\nSecond line."
    result = toolkit.TextTools.count_text(text)

    assert result["characters"] == len(text)
    assert result["characters_without_whitespace"] == len("".join(text.split()))
    assert result["words"] == 4
    assert result["lines"] == 2
    assert result["sentences_estimated"] == 2

    assert toolkit.TextTools.count_text("")["words"] == 0

    frequency = toolkit.TextTools.word_frequency("Apple apple, BANANA banana!")
    assert frequency["apple"] == 2
    assert frequency["banana"] == 2


def test_text_file_read(toolkit, tmp_path):
    file_path = tmp_path / "text.txt"
    file_path.write_bytes(b"\xef\xbb\xbfhello")

    assert toolkit.TextTools.read_text_file(file_path) == "hello"
    assert toolkit.TextTools.read_text_file(tmp_path / "missing") is None


def test_json_valid_bom_invalid_and_missing(toolkit, tmp_path, capsys):
    valid = tmp_path / "valid.json"
    valid.write_bytes(b"\xef\xbb\xbf" + b'{"a": 1}')

    toolkit.JSONTools.validate_file(valid)
    assert "Valid JSON" in capsys.readouterr().out

    toolkit.JSONTools.pretty_print(valid)
    assert '"a": 1' in capsys.readouterr().out

    invalid = tmp_path / "invalid.json"
    invalid.write_text("{bad", encoding="utf-8")
    toolkit.JSONTools.validate_file(invalid)
    assert "Invalid JSON" in capsys.readouterr().out

    toolkit.JSONTools.validate_file(tmp_path / "missing.json")
    assert "Could not open JSON" in capsys.readouterr().out


def test_csv_empty_and_irregular(toolkit, tmp_path, capsys):
    empty = tmp_path / "empty.csv"
    empty.write_text("", encoding="utf-8")

    toolkit.CSVTools.inspect(empty)
    assert "empty" in capsys.readouterr().out.lower()

    irregular = tmp_path / "irregular.csv"
    irregular.write_text("a,b\n1,2\n3\n", encoding="utf-8")

    toolkit.CSVTools.inspect(irregular)
    output = capsys.readouterr().out
    assert "different column count" in output.lower()


@pytest.mark.parametrize(
    ("func", "expected"),
    [
        (lambda module: module.Calculator.add(2, 3), 5),
        (lambda module: module.Calculator.subtract(5, 2), 3),
        (lambda module: module.Calculator.multiply(3, 4), 12),
        (lambda module: module.Calculator.divide(8, 2), 4),
        (lambda module: module.Calculator.power(2, 3), 8),
        (lambda module: module.Calculator.modulo(7, 3), 1),
    ],
)
def test_calculator_operations(toolkit, func, expected):
    assert func(toolkit) == expected


def test_calculator_zero_and_power_error(toolkit):
    with pytest.raises(ZeroDivisionError):
        toolkit.Calculator.divide(1, 0)

    with pytest.raises(ZeroDivisionError):
        toolkit.Calculator.modulo(1, 0)

    with pytest.raises(ValueError):
        toolkit.Calculator.power(-1, 0.5)


def test_unit_conversions(toolkit):
    assert toolkit.UnitConverter.convert_length(1, "km", "m") == 1000
    assert toolkit.UnitConverter.convert_length(12, "in", "cm") == pytest.approx(30.48)
    assert toolkit.UnitConverter.convert_weight(1, "kg", "g") == 1000
    assert toolkit.UnitConverter.convert_weight(1, "lb", "kg") == pytest.approx(
        0.45359237
    )

    with pytest.raises(ValueError):
        toolkit.UnitConverter.convert_length(1, "unknown", "m")


def test_date_difference_valid_and_invalid(toolkit, monkeypatch, capsys):
    inputs = iter(["2025-01-01", "2025-01-10"])
    monkeypatch.setattr(toolkit, "safe_input", lambda prompt: next(inputs))

    toolkit.DateTools.difference()
    assert "9 days" in capsys.readouterr().out

    inputs = iter(["invalid", "2025-01-10"])
    monkeypatch.setattr(toolkit, "safe_input", lambda prompt: next(inputs))

    toolkit.DateTools.difference()
    assert "Invalid date" in capsys.readouterr().out


def test_directory_report(toolkit, tmp_path, capsys):
    root = tmp_path / "scan"
    root.mkdir()
    (root / "file.txt").write_text("content", encoding="utf-8")

    toolkit.DirectoryReport.generate(root)

    report_file = Path.cwd() / "data" / "directory_report.json"
    assert report_file.exists()

    report = json.loads(report_file.read_text(encoding="utf-8"))
    assert any(entry["name"] == "file.txt" for entry in report["files"])
    assert "local paths" in capsys.readouterr().out.lower()


def test_atomic_json_save(toolkit, tmp_path):
    target = tmp_path / "nested" / "data.json"

    toolkit.atomic_json_save(target, {"ok": True})

    assert json.loads(target.read_text(encoding="utf-8")) == {"ok": True}
    assert not target.with_name(target.name + ".tmp").exists()


def test_notes_save_load_and_clear(toolkit, tmp_path, monkeypatch, capsys):
    target = tmp_path / "notes.json"
    monkeypatch.setattr(toolkit.Notes, "FILE", target)

    toolkit.Notes.save([{"content": "test", "created_at": "now"}])
    assert toolkit.Notes.load()[0]["content"] == "test"

    toolkit.Notes.clear()
    assert toolkit.Notes.load() == []
    assert "cleared" in capsys.readouterr().out.lower()


def test_notes_add_inputs(toolkit, tmp_path, monkeypatch, capsys):
    target = tmp_path / "notes.json"
    monkeypatch.setattr(toolkit.Notes, "FILE", target)
    monkeypatch.setattr(toolkit, "safe_input", lambda prompt: "new note")

    toolkit.Notes.add()

    assert toolkit.Notes.load()[0]["content"] == "new note"
    assert "saved" in capsys.readouterr().out.lower()


def test_tasks_add_and_complete(toolkit, tmp_path, monkeypatch, capsys):
    target = tmp_path / "tasks.json"
    monkeypatch.setattr(toolkit.TaskManager, "FILE", target)
    monkeypatch.setattr(toolkit, "safe_input", lambda prompt: "task description")

    toolkit.TaskManager.add()
    tasks = toolkit.TaskManager.load()
    assert tasks[0]["id"] == 1
    assert tasks[0]["completed"] is False

    inputs = iter(["1"])
    monkeypatch.setattr(toolkit, "safe_input", lambda prompt: next(inputs))
    monkeypatch.setattr(
        toolkit, "get_integer", lambda prompt, minimum=None, maximum=None: 1
    )

    toolkit.TaskManager.complete()

    assert toolkit.TaskManager.load()[0]["completed"] is True
    assert "Task completed" in capsys.readouterr().out


def test_statistics_valid_and_invalid(toolkit, monkeypatch, capsys):
    monkeypatch.setattr(toolkit, "safe_input", lambda prompt: "1 2 3")

    toolkit.StatisticsTools.calculate()
    output = capsys.readouterr().out
    assert "Mean" in output and "Median" in output

    monkeypatch.setattr(toolkit, "safe_input", lambda prompt: "1 nope")
    toolkit.StatisticsTools.calculate()
    assert "Invalid input" in capsys.readouterr().out


def test_random_number_and_shuffle(toolkit, monkeypatch, capsys):
    inputs = iter(["1", "1"])
    monkeypatch.setattr(toolkit, "safe_input", lambda prompt: next(inputs))

    toolkit.RandomTools.random_number()
    assert "Result: 1" in capsys.readouterr().out

    original = "abcde"
    monkeypatch.setattr(toolkit, "safe_input", lambda prompt: original)

    toolkit.RandomTools.shuffle_text()
    shuffled_output = capsys.readouterr().out

    # Ignore the display prefix and verify that shuffling preserves all characters.
    candidates = [
        line.split("[+] ", 1)[-1]
        for line in shuffled_output.splitlines()
        if "[+] " in line
    ]
    assert any("".join(sorted(candidate)) == "".join(sorted(original))
               for candidate in candidates)


def test_export_system_info(toolkit):
    toolkit.SystemInfo.export()

    file_path = Path.cwd() / "data" / "system_information.json"
    assert file_path.exists()
    assert json.loads(file_path.read_text(encoding="utf-8"))["python_version"]


def test_application_exit(toolkit, monkeypatch, capsys):
    monkeypatch.setattr(toolkit, "clear_screen", lambda: None)

    # show_menu is an instance method, so the replacement must accept self.
    monkeypatch.setattr(toolkit.Application, "show_menu", lambda self: None)

    monkeypatch.setattr(toolkit, "safe_input", lambda prompt: "24")

    toolkit.Application().run()

    assert "Goodbye" in capsys.readouterr().out
