from __future__ import annotations

import os
import sys
import json
import csv
import math
import hashlib
import platform
import statistics
import random
import logging
from pathlib import Path
from datetime import datetime
from collections import Counter

# ============================================================
# TERMINAL UTILITY SUITE
# Version: 1.1.0 | Python: 3.10+
# Standard-library only
# ============================================================

APP_NAME = "Terminal Utility Suite"
APP_VERSION = "1.1.0"
BASE_DIR = Path.cwd()
LOG_DIR = BASE_DIR / "logs"
DATA_DIR = BASE_DIR / "data"
LOG_FILE = LOG_DIR / "application.log"

for directory in (LOG_DIR, DATA_DIR):
    try:
        directory.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass


class Colors:
    RESET = "\033[0m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    GRAY = "\033[90m"
    BOLD = "\033[1m"


def color(text, code):
    if not sys.stdout.isatty():
        return str(text)
    return f"{code}{text}{Colors.RESET}"


class Logger:
    @staticmethod
    def write(message, level="INFO"):
        try:
            LOG_DIR.mkdir(parents=True, exist_ok=True)
            with LOG_FILE.open("a", encoding="utf-8") as file:
                file.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] [{level}] {message}\n")
        except OSError:
            pass

    @staticmethod
    def info(message): Logger.write(message, "INFO")
    @staticmethod
    def warning(message): Logger.write(message, "WARNING")
    @staticmethod
    def error(message): Logger.write(message, "ERROR")
    @staticmethod
    def debug(message): Logger.write(message, "DEBUG")


def clear_screen():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


def pause():
    safe_input("\nPress Enter to continue...")


def print_line(char="-", length=65):
    print(char * length)


def print_header(title):
    print_line("=")
    print(color(str(title).center(65), Colors.CYAN + Colors.BOLD))
    print_line("=")


def print_success(message): print(color("[+] " + str(message), Colors.GREEN))
def print_error(message): print(color("[-] " + str(message), Colors.RED))
def print_warning(message): print(color("[!] " + str(message), Colors.YELLOW))
def print_info(message): print(color("[i] " + str(message), Colors.BLUE))


def safe_input(prompt):
    try:
        return input(prompt).strip()
    except (KeyboardInterrupt, EOFError):
        print()
        return ""


def get_integer(prompt, minimum=None, maximum=None):
    while True:
        value = safe_input(prompt)
        if value == "":
            print_error("A value is required.")
            continue
        try:
            number = int(value)
            if minimum is not None and number < minimum:
                print_error(f"Minimum value is {minimum}.")
                continue
            if maximum is not None and number > maximum:
                print_error(f"Maximum value is {maximum}.")
                continue
            return number
        except ValueError:
            print_error("Please enter a valid integer.")


def get_float(prompt):
    while True:
        value = safe_input(prompt)
        try:
            number = float(value)
            if not math.isfinite(number):
                print_error("Please enter a finite number.")
                continue
            return number
        except ValueError:
            print_error("Please enter a valid number.")


def safe_path(prompt):
    value = safe_input(prompt)
    return Path(value).expanduser() if value else Path(".")


def atomic_json_save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    try:
        with temp.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
            file.write("\n")
        temp.replace(path)
    except Exception:
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            pass
        raise


# ============================================================
# SYSTEM INFORMATION
# ============================================================

class SystemInfo:
    @staticmethod
    def get_information():
        return {
            "operating_system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "architecture": platform.machine(),
            "processor": platform.processor() or "Not reported",
            "python_version": platform.python_version(),
            "hostname": platform.node(),
            "current_directory": str(Path.cwd()),
            "timestamp": datetime.now().isoformat()
        }

    @staticmethod
    def display():
        print_header("SYSTEM INFORMATION")
        for key, value in SystemInfo.get_information().items():
            print(f"{key.replace('_', ' ').title():25}: {value}")

    @staticmethod
    def export():
        output = DATA_DIR / "system_information.json"
        try:
            atomic_json_save(output, SystemInfo.get_information())
            print_success(f"Saved to {output}")
            print_warning("Review this file before sharing; it may contain identifying system details.")
        except OSError as error:
            print_error(f"Could not export information: {error}")


# ============================================================
# FILE SIZE AND FILE ANALYSIS
# ============================================================

class FileSize:
    @staticmethod
    def format_size(size):
        if size < 0:
            return "Unknown"
        units = ("B", "KB", "MB", "GB", "TB", "PB")
        value = float(size)
        for unit in units:
            if value < 1024 or unit == units[-1]:
                return f"{value:.2f} {unit}"
            value /= 1024
        return f"{value:.2f} PB"

    @staticmethod
    def get_size(path):
        try:
            return Path(path).stat().st_size
        except OSError:
            return None

    @staticmethod
    def directory_size(path):
        total = 0
        try:
            for item in Path(path).rglob("*"):
                try:
                    if item.is_file() and not item.is_symlink():
                        total += item.stat().st_size
                except OSError:
                    continue
        except OSError:
            pass
        return total


class FileAnalyzer:
    @staticmethod
    def analyze_file(path):
        path = Path(path).expanduser()
        if not path.exists():
            print_error("File does not exist.")
            return
        if not path.is_file():
            print_error("Selected path is not a file.")
            return
        try:
            stat = path.stat()
            print_header("FILE ANALYSIS")
            print(f"Name       : {path.name}")
            print(f"Path       : {path.resolve()}")
            print(f"Extension  : {path.suffix or 'No extension'}")
            print(f"Size       : {FileSize.format_size(stat.st_size)}")
            print(f"Modified   : {datetime.fromtimestamp(stat.st_mtime)}")
            print(f"Readable    : {os.access(path, os.R_OK)}")
            print(f"Writable    : {os.access(path, os.W_OK)}")
            if path.suffix.lower() in {".txt", ".py", ".md", ".json", ".csv"}:
                try:
                    with path.open("r", encoding="utf-8-sig", errors="replace") as file:
                        content = file.read()
                    print(f"Characters : {len(content)}")
                    print(f"Lines      : {len(content.splitlines())}")
                    print(f"Words      : {len(content.split())}")
                except OSError as error:
                    print_warning(f"Text preview unavailable: {error}")
        except OSError as error:
            print_error(f"Could not analyze file: {error}")

    @staticmethod
    def analyze_directory(path):
        path = Path(path).expanduser()
        if not path.is_dir():
            print_error("Invalid directory.")
            return
        extensions, file_sizes = Counter(), []
        total_files = total_dirs = errors = 0
        print_info("Scanning directory...")
        try:
            for item in path.rglob("*"):
                try:
                    if item.is_symlink():
                        continue
                    if item.is_dir():
                        total_dirs += 1
                    elif item.is_file():
                        size = item.stat().st_size
                        total_files += 1
                        file_sizes.append(size)
                        extensions[item.suffix.lower() or "<no extension>"] += 1
                except OSError:
                    errors += 1
        except OSError:
            errors += 1
        print_header("DIRECTORY ANALYSIS")
        print(f"Directory      : {path.resolve()}")
        print(f"Files          : {total_files}")
        print(f"Directories     : {total_dirs}")
        print(f"Total size     : {FileSize.format_size(sum(file_sizes))}")
        print(f"Scan errors    : {errors}")
        if file_sizes:
            print(f"Average size   : {FileSize.format_size(statistics.mean(file_sizes))}")
            print(f"Largest file   : {FileSize.format_size(max(file_sizes))}")
            print(f"Smallest file  : {FileSize.format_size(min(file_sizes))}")
        print("\nFile extensions:")
        for extension, count in extensions.most_common():
            print(f"{extension:20} {count:8}")

    @staticmethod
    def list_files(path):
        path = Path(path).expanduser()
        if not path.is_dir():
            print_error("Invalid directory.")
            return
        print_header("FILE LIST")
        try:
            for item in sorted(path.iterdir(), key=lambda p: p.name.casefold()):
                try:
                    if item.is_file():
                        size = FileSize.get_size(item)
                        print(f"[FILE] {item.name:40} {FileSize.format_size(size) if size is not None else 'Unknown'}")
                    elif item.is_dir():
                        print(color(f"[DIR]  {item.name}", Colors.CYAN))
                except OSError:
                    print_warning(f"Could not inspect: {item.name}")
        except OSError as error:
            print_error(f"Could not list directory: {error}")


# ============================================================
# FILE SEARCH
# ============================================================

class FileSearch:
    @staticmethod
    def search(directory, query):
        directory = Path(directory).expanduser()
        if not directory.is_dir():
            print_error("Directory not found or is not a directory.")
            return
        if not query:
            print_error("Search text cannot be empty.")
            return
        results, errors = [], 0
        print_info("Searching...")
        try:
            for item in directory.rglob("*"):
                try:
                    if query.casefold() in item.name.casefold():
                        results.append(item)
                except OSError:
                    errors += 1
        except OSError:
            errors += 1
        print_header("SEARCH RESULTS")
        if not results:
            print_warning("No matching entries found.")
        else:
            for item in results:
                print(f"{'[DIR]' if item.is_dir() else '[FILE]'} {item}")
            print(f"\nTotal results: {len(results)}")
        if errors:
            print_warning(f"Some entries could not be inspected ({errors}).")


# ============================================================
# HASH TOOLS / DUPLICATES
# ============================================================

class HashTools:
    ALGORITHMS = ("md5", "sha1", "sha256", "sha512")

    @staticmethod
    def calculate_hash(path, algorithm="sha256"):
        path = Path(path).expanduser()
        if not path.is_file():
            raise ValueError("Selected path is not a file.")
        if algorithm not in HashTools.ALGORITHMS:
            raise ValueError("Unsupported hash algorithm.")
        hasher = hashlib.new(algorithm)
        with path.open("rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    @staticmethod
    def display_hash(path):
        print_header("FILE HASH")
        for algorithm in HashTools.ALGORITHMS:
            try:
                print(f"{algorithm.upper():10}: {HashTools.calculate_hash(path, algorithm)}")
            except (OSError, ValueError) as error:
                print_error(str(error))
                return


class DuplicateDetector:
    @staticmethod
    def scan(directory):
        directory = Path(directory).expanduser()
        if not directory.is_dir():
            print_error("Invalid directory.")
            return
        size_map, errors = {}, 0
        print_info("Collecting files...")
        try:
            for item in directory.rglob("*"):
                try:
                    if item.is_file() and not item.is_symlink():
                        size_map.setdefault(item.stat().st_size, []).append(item)
                except OSError:
                    errors += 1
        except OSError:
            errors += 1
        potential = [group for group in size_map.values() if len(group) > 1]
        duplicates = []
        print_info("Comparing hashes...")
        for group in potential:
            hashes = {}
            for item in group:
                try:
                    hashes.setdefault(HashTools.calculate_hash(item), []).append(item)
                except (OSError, ValueError):
                    errors += 1
            duplicates.extend(files for files in hashes.values() if len(files) > 1)
        print_header("DUPLICATE FILES")
        if not duplicates:
            print_success("No duplicates found.")
        else:
            for index, group in enumerate(duplicates, 1):
                print(f"\nGroup {index}:")
                for item in group:
                    print(f"  {item}")
            print(f"\nDuplicate groups: {len(duplicates)}")
            print_warning("This tool reports duplicates only; it does not delete files.")
        if errors:
            print_warning(f"Some files could not be inspected ({errors}).")


# ============================================================
# TEXT TOOLS
# ============================================================

class TextTools:
    @staticmethod
    def count_text(text):
        return {
            "characters": len(text),
            "characters_without_whitespace": len("".join(text.split())),
            "words": len(text.split()),
            "lines": len(text.splitlines()),
            "sentences_estimated": sum(text.count(mark) for mark in (".", "!", "?"))
        }

    @staticmethod
    def analyze_text():
        print_header("TEXT ANALYZER")
        text = safe_input("Enter text: ")
        for key, value in TextTools.count_text(text).items():
            print(f"{key.replace('_', ' ').title():30}: {value}")

    @staticmethod
    def read_text_file(path):
        try:
            with Path(path).expanduser().open("r", encoding="utf-8-sig", errors="replace") as file:
                return file.read()
        except OSError as error:
            print_error(f"Could not read text file: {error}")
            return None

    @staticmethod
    def word_frequency(text):
        words = text.casefold().split()
        cleaned = [word.strip(".,!?;:\"'()[]{}<>،؛") for word in words]
        return Counter(word for word in cleaned if word)

    @staticmethod
    def display_frequency():
        text = safe_input("Enter text: ")
        print_header("WORD FREQUENCY")
        frequency = TextTools.word_frequency(text)
        if not frequency:
            print_warning("No words to count.")
            return
        for word, count in frequency.most_common(20):
            print(f"{word:25} {count}")


# ============================================================
# JSON TOOLS
# ============================================================

class JSONTools:
    @staticmethod
    def validate_file(path):
        path = Path(path).expanduser()
        print_header("JSON VALIDATION")
        try:
            with path.open("r", encoding="utf-8-sig") as file:
                data = json.load(file)
            print_success("Valid JSON.")
            print(f"Root type: {type(data).__name__}")
            if isinstance(data, dict):
                print(f"Keys: {len(data)}")
                for key, value in data.items():
                    print(f"  {key}: {type(value).__name__}")
            elif isinstance(data, list):
                print(f"Items: {len(data)}")
        except json.JSONDecodeError as error:
            print_error(f"Invalid JSON at line {error.lineno}, column {error.colno}: {error.msg}")
        except OSError as error:
            print_error(f"Could not open JSON file: {error}")
        except UnicodeError as error:
            print_error(f"Encoding error: {error}")

    @staticmethod
    def pretty_print(path):
        path = Path(path).expanduser()
        try:
            with path.open("r", encoding="utf-8-sig") as file:
                data = json.load(file)
            print(json.dumps(data, indent=4, ensure_ascii=False))
        except json.JSONDecodeError as error:
            print_error(f"Invalid JSON at line {error.lineno}, column {error.colno}: {error.msg}")
        except OSError as error:
            print_error(f"Could not open JSON file: {error}")
        except UnicodeError as error:
            print_error(f"Encoding error: {error}")


# ============================================================
# CSV ANALYSIS
# ============================================================

class CSVTools:
    @staticmethod
    def inspect(path):
        path = Path(path).expanduser()
        try:
            with path.open("r", encoding="utf-8-sig", newline="") as file:
                reader = csv.reader(file)
                rows = list(reader)
            print_header("CSV ANALYSIS")
            if not rows:
                print_warning("CSV file is empty.")
                return
            widths = [len(row) for row in rows]
            expected = widths[0]
            print(f"Rows (including header if present): {len(rows)}")
            print(f"Columns (first row): {expected}")
            irregular = [(index + 1, width) for index, width in enumerate(widths) if width != expected]
            if irregular:
                print_warning(f"{len(irregular)} row(s) have a different column count.")
                for row_num, width in irregular[:10]:
                    print(f"  Row {row_num}: {width} columns (expected {expected})")
            print("\nFirst rows:")
            for row in rows[:10]:
                print(" | ".join(str(value) for value in row))
            if len(rows) == 1:
                print_info("Only one row was found; it may be a header or a single record.")
        except csv.Error as error:
            print_error(f"CSV parsing error: {error}")
        except OSError as error:
            print_error(f"Could not read CSV file: {error}")
        except UnicodeError as error:
            print_error(f"Encoding error: {error}")


# ============================================================
# CALCULATOR
# ============================================================

class Calculator:
    @staticmethod
    def add(a, b): return a + b
    @staticmethod
    def subtract(a, b): return a - b
    @staticmethod
    def multiply(a, b): return a * b
    @staticmethod
    def divide(a, b):
        if b == 0: raise ZeroDivisionError("Cannot divide by zero.")
        return a / b
    @staticmethod
    def power(a, b):
        result = a ** b
        if isinstance(result, complex) or not math.isfinite(float(result)):
            raise ValueError("Result is outside the supported numeric range.")
        return result
    @staticmethod
    def modulo(a, b):
        if b == 0: raise ZeroDivisionError("Modulo by zero.")
        return a % b

    @staticmethod
    def calculate():
        print_header("CALCULATOR")
        a, b = get_float("First number: "), get_float("Second number: ")
        print("\n1. Add\n2. Subtract\n3. Multiply\n4. Divide\n5. Power\n6. Modulo")
        choice = get_integer("\nOperation: ", 1, 6)
        operations = {
            1: Calculator.add, 2: Calculator.subtract, 3: Calculator.multiply,
            4: Calculator.divide, 5: Calculator.power, 6: Calculator.modulo
        }
        try:
            result = operations[choice](a, b)
            if isinstance(result, float) and not math.isfinite(result):
                raise ValueError("Result is not finite.")
            print_success(f"Result: {result}")
        except (ArithmeticError, ValueError, OverflowError) as error:
            print_error(str(error))


# ============================================================
# UNIT CONVERTER
# ============================================================

class UnitConverter:
    LENGTH = {"mm": 0.001, "cm": 0.01, "m": 1, "km": 1000, "inch": 0.0254, "in": 0.0254, "ft": 0.3048, "mile": 1609.344}
    WEIGHT = {"mg": 0.000001, "g": 0.001, "kg": 1, "ton": 1000, "lb": 0.45359237}

    @staticmethod
    def _convert(value, source, target, units):
        source, target = source.casefold().strip(), target.casefold().strip()
        if source not in units or target not in units:
            raise ValueError(f"Unknown unit. Supported units: {', '.join(units)}")
        result = value * units[source] / units[target]
        if not math.isfinite(result):
            raise ValueError("Conversion result is not finite.")
        return result

    @staticmethod
    def convert_length(value, source, target):
        return UnitConverter._convert(value, source, target, UnitConverter.LENGTH)

    @staticmethod
    def convert_weight(value, source, target):
        return UnitConverter._convert(value, source, target, UnitConverter.WEIGHT)

    @staticmethod
    def menu():
        print_header("UNIT CONVERTER")
        print("1. Length\n2. Weight")
        choice = get_integer("\nSelect: ", 1, 2)
        value, source, target = get_float("Value: "), safe_input("Source unit: "), safe_input("Target unit: ")
        try:
            result = UnitConverter.convert_length(value, source, target) if choice == 1 else UnitConverter.convert_weight(value, source, target)
            print_success(f"Result: {result:.8g} {target}")
        except ValueError as error:
            print_error(str(error))


# ============================================================
# DATE UTILITIES
# ============================================================

class DateTools:
    @staticmethod
    def display():
        now = datetime.now()
        print_header("DATE AND TIME")
        print(f"Local time : {now}")
        print(f"Date       : {now.date()}")
        print(f"Time       : {now.time()}")
        print(f"Weekday    : {now.strftime('%A')}")
        print(f"Month      : {now.strftime('%B')}")
        print(f"Timestamp  : {now.timestamp()}")

    @staticmethod
    def difference():
        print_header("DATE DIFFERENCE")
        first, second = safe_input("First date (YYYY-MM-DD): "), safe_input("Second date (YYYY-MM-DD): ")
        try:
            a, b = datetime.strptime(first, "%Y-%m-%d"), datetime.strptime(second, "%Y-%m-%d")
            print_success(f"Difference: {abs((b - a).days)} days")
        except ValueError:
            print_error("Invalid date. Use YYYY-MM-DD and a real calendar date.")


# ============================================================
# DIRECTORY REPORT
# ============================================================

class DirectoryReport:
    @staticmethod
    def generate(directory):
        directory = Path(directory).expanduser()
        if not directory.is_dir():
            print_error("Invalid directory.")
            return
        report = {"directory": str(directory.resolve()), "generated_at": datetime.now().isoformat(), "files": [], "directories": [], "errors": []}
        try:
            for item in directory.rglob("*"):
                try:
                    if item.is_symlink():
                        continue
                    if item.is_dir():
                        report["directories"].append(str(item))
                    elif item.is_file():
                        report["files"].append({"name": item.name, "path": str(item), "size": item.stat().st_size, "extension": item.suffix})
                except OSError as error:
                    report["errors"].append(f"{item}: {error}")
        except OSError as error:
            report["errors"].append(str(error))
        output = DATA_DIR / "directory_report.json"
        try:
            atomic_json_save(output, report)
            print_success(f"Report saved: {output}")
            print_warning("The report contains local paths. Review it before sharing.")
            if report["errors"]:
                print_warning(f"Scan completed with {len(report['errors'])} error(s).")
        except OSError as error:
            print_error(f"Could not save report: {error}")


# ============================================================
# NOTES
# ============================================================

class Notes:
    FILE = DATA_DIR / "notes.json"

    @staticmethod
    def load():
        if not Notes.FILE.exists():
            return []
        try:
            with Notes.FILE.open("r", encoding="utf-8-sig") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("Notes data must be a list.")
            return data
        except (OSError, json.JSONDecodeError, ValueError) as error:
            print_warning(f"Notes file could not be loaded: {error}")
            return []

    @staticmethod
    def save(notes):
        atomic_json_save(Notes.FILE, notes)

    @staticmethod
    def add():
        content = safe_input("Enter note: ")
        if not content:
            print_warning("Empty note.")
            return
        notes = Notes.load()
        notes.append({"content": content, "created_at": datetime.now().isoformat()})
        try:
            Notes.save(notes)
            print_success("Note saved.")
        except OSError as error:
            print_error(f"Could not save note: {error}")

    @staticmethod
    def display():
        notes = Notes.load()
        print_header("NOTES")
        if not notes:
            print_warning("No notes.")
            return
        for index, note in enumerate(notes, 1):
            if isinstance(note, dict):
                print(f"{index}. {note.get('content', '[Invalid note]')}")
                print(color(f"   {note.get('created_at', 'Unknown date')}", Colors.GRAY))
            else:
                print(f"{index}. [Invalid note entry]")

    @staticmethod
    def clear():
        try:
            Notes.save([])
            print_success("Notes cleared.")
        except OSError as error:
            print_error(f"Could not clear notes: {error}")


# ============================================================
# TASK MANAGER
# ============================================================

class TaskManager:
    FILE = DATA_DIR / "tasks.json"

    @staticmethod
    def load():
        if not TaskManager.FILE.exists():
            return []
        try:
            with TaskManager.FILE.open("r", encoding="utf-8-sig") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("Task data must be a list.")
            return data
        except (OSError, json.JSONDecodeError, ValueError) as error:
            print_warning(f"Tasks file could not be loaded: {error}")
            return []

    @staticmethod
    def save(tasks):
        atomic_json_save(TaskManager.FILE, tasks)

    @staticmethod
    def add():
        description = safe_input("Task description: ")
        if not description:
            print_warning("Empty task.")
            return
        tasks = TaskManager.load()
        numeric_ids = [task.get("id", 0) for task in tasks if isinstance(task, dict) and isinstance(task.get("id"), int)]
        next_id = max(numeric_ids, default=0) + 1
        tasks.append({"id": next_id, "description": description, "completed": False, "created_at": datetime.now().isoformat()})
        try:
            TaskManager.save(tasks)
            print_success("Task added.")
        except OSError as error:
            print_error(f"Could not save task: {error}")

    @staticmethod
    def list_tasks():
        tasks = TaskManager.load()
        print_header("TASKS")
        if not tasks:
            print_warning("No tasks.")
            return
        for task in tasks:
            if not isinstance(task, dict):
                print("[Invalid task entry]")
                continue
            status = "DONE" if task.get("completed") else "PENDING"
            print(f"{task.get('id', '?'):>4} | {status:10} | {task.get('description', '[Missing description]')}")

    @staticmethod
    def complete():
        tasks = TaskManager.load()
        if not tasks:
            print_warning("No tasks.")
            return
        TaskManager.list_tasks()
        task_id = get_integer("\nTask ID: ", 1)
        for task in tasks:
            if isinstance(task, dict) and task.get("id") == task_id:
                task["completed"] = True
                try:
                    TaskManager.save(tasks)
                    print_success("Task completed.")
                except OSError as error:
                    print_error(f"Could not save task: {error}")
                return
        print_error("Task not found.")


# ============================================================
# STATISTICS
# ============================================================

class StatisticsTools:
    @staticmethod
    def calculate():
        print_header("STATISTICS")
        raw = safe_input("Numbers separated by spaces: ")
        if not raw:
            print_warning("No numbers entered.")
            return
        try:
            numbers = [float(value) for value in raw.split()]
            if not numbers or not all(math.isfinite(value) for value in numbers):
                print_error("Enter one or more finite numbers.")
                return
            print(f"Count      : {len(numbers)}")
            print(f"Sum        : {sum(numbers)}")
            print(f"Mean       : {statistics.mean(numbers)}")
            print(f"Median     : {statistics.median(numbers)}")
            print(f"Min        : {min(numbers)}")
            print(f"Max        : {max(numbers)}")
            print(f"Range      : {max(numbers) - min(numbers)}")
            if len(numbers) > 1:
                print(f"Variance   : {statistics.variance(numbers)}")
                print(f"Std dev    : {statistics.stdev(numbers)}")
        except ValueError:
            print_error("Invalid input. Enter numbers separated by spaces.")
        except (OverflowError, ArithmeticError) as error:
            print_error(f"Could not calculate statistics: {error}")


# ============================================================
# RANDOM UTILITIES
# ============================================================

class RandomTools:
    @staticmethod
    def random_number():
        print_header("RANDOM NUMBER")
        minimum, maximum = get_integer("Minimum: "), get_integer("Maximum: ")
        if minimum > maximum:
            print_error("Minimum cannot exceed maximum.")
            return
        print_success(f"Result: {random.randint(minimum, maximum)}")

    @staticmethod
    def shuffle_text():
        text = safe_input("Text: ")
        if not text:
            print_warning("No text entered.")
            return
        characters = list(text)
        random.shuffle(characters)
        print_success("".join(characters))


# ============================================================
# APPLICATION
# ============================================================

class Application:
    def __init__(self):
        Logger.info(f"{APP_NAME} v{APP_VERSION} started.")

    @staticmethod
    def show_menu():
        print_header(f"{APP_NAME} v{APP_VERSION}")
        options = [
            "System information", "File analysis", "Directory analysis", "File listing",
            "File search", "File hash", "Duplicate detection", "Text analysis",
            "Word frequency", "JSON validation", "JSON pretty print", "CSV analysis",
            "Calculator", "Unit converter", "Date and time", "Date difference",
            "Directory report", "Notes", "Tasks", "Statistics", "Random number",
            "Shuffle text", "Export system info", "Exit"
        ]
        for index, item in enumerate(options, 1):
            print(f"{index:2}. {item}")
        print_line()

    def run(self):
        actions = {
            "1": lambda: SystemInfo.display(),
            "2": lambda: FileAnalyzer.analyze_file(safe_path("File path: ")),
            "3": lambda: FileAnalyzer.analyze_directory(safe_path("Directory: ")),
            "4": lambda: FileAnalyzer.list_files(safe_path("Directory: ")),
            "5": lambda: FileSearch.search(safe_path("Directory: "), safe_input("Search name: ")),
            "6": lambda: HashTools.display_hash(safe_path("File path: ")),
            "7": lambda: DuplicateDetector.scan(safe_path("Directory: ")),
            "8": lambda: TextTools.analyze_text(),
            "9": lambda: TextTools.display_frequency(),
            "10": lambda: JSONTools.validate_file(safe_path("JSON file: ")),
            "11": lambda: JSONTools.pretty_print(safe_path("JSON file: ")),
            "12": lambda: CSVTools.inspect(safe_path("CSV file: ")),
            "13": lambda: Calculator.calculate(),
            "14": lambda: UnitConverter.menu(),
            "15": lambda: DateTools.display(),
            "16": lambda: DateTools.difference(),
            "17": lambda: DirectoryReport.generate(safe_path("Directory: ")),
            "18": lambda: self.notes_menu(),
            "19": lambda: self.tasks_menu(),
            "20": lambda: StatisticsTools.calculate(),
            "21": lambda: RandomTools.random_number(),
            "22": lambda: RandomTools.shuffle_text(),
            "23": lambda: SystemInfo.export(),
        }
        while True:
            clear_screen()
            self.show_menu()
            choice = safe_input("Select an option: ")
            if choice == "24":
                Logger.info("Application terminated.")
                print_success("Goodbye.")
                return
            action = actions.get(choice)
            if action is None:
                print_error("Invalid option.")
            else:
                try:
                    action()
                except Exception as error:
                    Logger.error(f"Option {choice} failed: {error}")
                    print_error(f"Operation failed: {error}")
            pause()

    @staticmethod
    def notes_menu():
        while True:
            clear_screen()
            print_header("NOTES MANAGER")
            print("1. Add note\n2. Show notes\n3. Clear notes\n4. Back")
            choice = safe_input("\nSelect: ")
            if choice == "1":
                Notes.add()
            elif choice == "2":
                Notes.display()
            elif choice == "3":
                if safe_input("Clear all notes? (yes/no): ").casefold() == "yes":
                    Notes.clear()
                else:
                    print_info("Cancelled.")
            elif choice == "4":
                return
            else:
                print_error("Invalid option.")
            pause()

    @staticmethod
    def tasks_menu():
        while True:
            clear_screen()
            print_header("TASK MANAGER")
            print("1. Add task\n2. List tasks\n3. Complete task\n4. Back")
            choice = safe_input("\nSelect: ")
            if choice == "1":
                TaskManager.add()
            elif choice == "2":
                TaskManager.list_tasks()
            elif choice == "3":
                TaskManager.complete()
            elif choice == "4":
                return
            else:
                print_error("Invalid option.")
            pause()


def main():
    try:
        Application().run()
    except KeyboardInterrupt:
        print()
        print_warning("Interrupted by user.")
        Logger.warning("Application interrupted.")
    except Exception as error:
        print_error(f"Unexpected error: {error}")
        Logger.error(f"Unhandled exception: {error}")


if __name__ == "__main__":
    main()
