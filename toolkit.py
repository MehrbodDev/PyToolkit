from __future__ import annotations

import os
import sys
import json
import csv
import time
import math
import hashlib
import platform
import statistics
import textwrap
from pathlib import Path
from datetime import datetime
from collections import Counter


# ============================================================
# TERMINAL UTILITY SUITE
# Version: 1.0.0
# Python: 3.10+
# ============================================================

APP_NAME = "Terminal Utility Suite"
APP_VERSION = "1.0.0"
BASE_DIR = Path.cwd()
LOG_DIR = BASE_DIR / "logs"
DATA_DIR = BASE_DIR / "data"
LOG_FILE = LOG_DIR / "application.log"

LOG_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)


# ============================================================
# COLOR SYSTEM
# ============================================================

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
    return f"{code}{text}{Colors.RESET}"


# ============================================================
# LOGGING
# ============================================================

class Logger:

    @staticmethod
    def write(message, level="INFO"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        entry = f"[{timestamp}] [{level}] {message}"

        try:
            with LOG_FILE.open("a", encoding="utf-8") as file:
                file.write(entry + "\n")
        except OSError:
            pass

    @staticmethod
    def info(message):
        Logger.write(message, "INFO")

    @staticmethod
    def warning(message):
        Logger.write(message, "WARNING")

    @staticmethod
    def error(message):
        Logger.write(message, "ERROR")

    @staticmethod
    def debug(message):
        Logger.write(message, "DEBUG")


# ============================================================
# TERMINAL HELPERS
# ============================================================

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input("\nPress Enter to continue...")


def print_line(char="-", length=65):
    print(char * length)


def print_header(title):
    print_line("=")
    print(color(title.center(65), Colors.CYAN + Colors.BOLD))
    print_line("=")


def print_success(message):
    print(color("[+] " + message, Colors.GREEN))


def print_error(message):
    print(color("[-] " + message, Colors.RED))


def print_warning(message):
    print(color("[!] " + message, Colors.YELLOW))


def print_info(message):
    print(color("[i] " + message, Colors.BLUE))


def safe_input(prompt):
    try:
        return input(prompt).strip()
    except (KeyboardInterrupt, EOFError):
        print()
        return ""


def get_integer(prompt, minimum=None, maximum=None):
    while True:
        value = safe_input(prompt)

        try:
            number = int(value)

            if minimum is not None and number < minimum:
                print_error(f"Minimum value is {minimum}")
                continue

            if maximum is not None and number > maximum:
                print_error(f"Maximum value is {maximum}")
                continue

            return number

        except ValueError:
            print_error("Please enter a valid integer.")


def get_float(prompt):
    while True:
        value = safe_input(prompt)

        try:
            return float(value)
        except ValueError:
            print_error("Please enter a valid number.")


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
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "hostname": platform.node(),
            "current_directory": str(Path.cwd()),
            "timestamp": datetime.now().isoformat()
        }

    @staticmethod
    def display():

        print_header("SYSTEM INFORMATION")

        info = SystemInfo.get_information()

        for key, value in info.items():
            print(f"{key.replace('_', ' ').title():25}: {value}")

    @staticmethod
    def export():

        info = SystemInfo.get_information()

        filename = DATA_DIR / "system_information.json"

        with filename.open("w", encoding="utf-8") as file:
            json.dump(info, file, indent=4, ensure_ascii=False)

        print_success(f"Saved to {filename}")


# ============================================================
# FILE SIZE UTILITIES
# ============================================================

class FileSize:

    @staticmethod
    def format_size(size):

        units = ["B", "KB", "MB", "GB", "TB", "PB"]

        value = float(size)

        for unit in units:

            if value < 1024 or unit == units[-1]:
                return f"{value:.2f} {unit}"

            value /= 1024

    @staticmethod
    def get_size(path):

        try:
            return Path(path).stat().st_size
        except OSError:
            return 0

    @staticmethod
    def directory_size(path):

        total = 0

        try:
            for item in Path(path).rglob("*"):

                if item.is_file():

                    try:
                        total += item.stat().st_size
                    except OSError:
                        pass

        except OSError:
            pass

        return total


# ============================================================
# FILE ANALYZER
# ============================================================

class FileAnalyzer:

    @staticmethod
    def analyze_file(path):

        path = Path(path)

        if not path.exists():
            print_error("File does not exist.")
            return

        if not path.is_file():
            print_error("Selected path is not a file.")
            return

        try:

            size = path.stat().st_size
            modified = datetime.fromtimestamp(
                path.stat().st_mtime
            )

            extension = path.suffix or "No extension"

            print_header("FILE ANALYSIS")

            print(f"Name       : {path.name}")
            print(f"Path       : {path.resolve()}")
            print(f"Extension  : {extension}")
            print(f"Size       : {FileSize.format_size(size)}")
            print(f"Modified   : {modified}")
            print(f"Readable    : {os.access(path, os.R_OK)}")
            print(f"Writable    : {os.access(path, os.W_OK)}")

            if extension.lower() in (
                ".txt", ".py", ".md", ".json", ".csv"
            ):

                try:

                    with path.open(
                        "r",
                        encoding="utf-8",
                        errors="replace"
                    ) as file:

                        content = file.read()

                    print(f"Characters : {len(content)}")
                    print(f"Lines      : {len(content.splitlines())}")
                    print(f"Words      : {len(content.split())}")

                except OSError as error:
                    print_warning(str(error))

        except OSError as error:
            print_error(str(error))

    @staticmethod
    def analyze_directory(path):

        path = Path(path)

        if not path.exists() or not path.is_dir():
            print_error("Invalid directory.")
            return

        extensions = Counter()
        file_sizes = []
        total_files = 0
        total_dirs = 0
        errors = 0

        print_info("Scanning directory...")

        for item in path.rglob("*"):

            try:

                if item.is_dir():
                    total_dirs += 1

                elif item.is_file():

                    total_files += 1

                    size = item.stat().st_size

                    file_sizes.append(size)

                    extensions[item.suffix.lower() or "<no extension>"] += 1

            except OSError:
                errors += 1

        total_size = sum(file_sizes)

        print_header("DIRECTORY ANALYSIS")

        print(f"Directory      : {path.resolve()}")
        print(f"Files          : {total_files}")
        print(f"Directories     : {total_dirs}")
        print(f"Total size     : {FileSize.format_size(total_size)}")
        print(f"Scan errors    : {errors}")

        if file_sizes:

            print(
                f"Average size   : "
                f"{FileSize.format_size(statistics.mean(file_sizes))}"
            )

            print(
                f"Largest file   : "
                f"{FileSize.format_size(max(file_sizes))}"
            )

            print(
                f"Smallest file  : "
                f"{FileSize.format_size(min(file_sizes))}"
            )

        print("\nFile extensions:")

        for extension, count in extensions.most_common():

            print(f"{extension:20} {count:8}")

    @staticmethod
    def list_files(path):

        path = Path(path)

        if not path.exists() or not path.is_dir():
            print_error("Invalid directory.")
            return

        print_header("FILE LIST")

        for item in sorted(path.iterdir()):

            if item.is_file():

                size = FileSize.format_size(
                    FileSize.get_size(item)
                )

                print(f"[FILE] {item.name:40} {size}")

            elif item.is_dir():

                print(color(
                    f"[DIR]  {item.name}",
                    Colors.CYAN
                ))


# ============================================================
# FILE SEARCH
# ============================================================

class FileSearch:

    @staticmethod
    def search(directory, query):

        directory = Path(directory)

        if not directory.exists():
            print_error("Directory not found.")
            return

        results = []

        print_info("Searching...")

        for item in directory.rglob("*"):

            try:

                if query.lower() in item.name.lower():

                    results.append(item)

            except OSError:
                pass

        print_header("SEARCH RESULTS")

        if not results:

            print_warning("No matching files found.")
            return

        for item in results:

            print(
                f"{'[DIR]' if item.is_dir() else '[FILE]'} "
                f"{item}"
            )

        print(f"\nTotal results: {len(results)}")


# ============================================================
# HASH UTILITIES
# ============================================================

class HashTools:

    @staticmethod
    def calculate_hash(path, algorithm="sha256"):

        path = Path(path)

        if not path.is_file():
            raise ValueError("Not a file.")

        hasher = hashlib.new(algorithm)

        with path.open("rb") as file:

            while True:

                chunk = file.read(1024 * 1024)

                if not chunk:
                    break

                hasher.update(chunk)

        return hasher.hexdigest()

    @staticmethod
    def display_hash(path):

        path = Path(path)

        print_header("FILE HASH")

        for algorithm in ("md5", "sha1", "sha256", "sha512"):

            try:

                result = HashTools.calculate_hash(
                    path,
                    algorithm
                )

                print(f"{algorithm.upper():10}: {result}")

            except Exception as error:

                print_error(str(error))


# ============================================================
# DUPLICATE FILE DETECTOR
# ============================================================

class DuplicateDetector:

    @staticmethod
    def scan(directory):

        directory = Path(directory)

        if not directory.is_dir():
            print_error("Invalid directory.")
            return

        size_map = {}

        print_info("Collecting files...")

        for item in directory.rglob("*"):

            try:

                if item.is_file():

                    size = item.stat().st_size

                    size_map.setdefault(size, []).append(item)

            except OSError:
                pass

        potential_groups = [
            files
            for files in size_map.values()
            if len(files) > 1
        ]

        duplicates = []

        print_info("Comparing hashes...")

        for group in potential_groups:

            hashes = {}

            for item in group:

                try:

                    digest = HashTools.calculate_hash(item)

                    hashes.setdefault(digest, []).append(item)

                except OSError:
                    pass

            for files in hashes.values():

                if len(files) > 1:

                    duplicates.append(files)

        print_header("DUPLICATE FILES")

        if not duplicates:

            print_success("No duplicates found.")
            return

        for index, group in enumerate(duplicates, 1):

            print(f"\nGroup {index}:")

            for item in group:

                print(f"  {item}")

        print(
            f"\nDuplicate groups: {len(duplicates)}"
        )

        print_warning(
            "This tool only reports duplicates; "
            "it does not delete files."
        )


# ============================================================
# TEXT FILE TOOLS
# ============================================================

class TextTools:

    @staticmethod
    def count_text(text):

        return {
            "characters": len(text),
            "characters_without_spaces": len(
                text.replace(" ", "").replace("\n", "")
            ),
            "words": len(text.split()),
            "lines": len(text.splitlines()),
            "sentences": text.count(".")
        }

    @staticmethod
    def analyze_text():

        print_header("TEXT ANALYZER")

        text = safe_input("Enter text: ")

        results = TextTools.count_text(text)

        for key, value in results.items():

            print(f"{key.replace('_', ' ').title():30}: {value}")

    @staticmethod
    def read_text_file(path):

        path = Path(path)

        try:

            with path.open(
                "r",
                encoding="utf-8",
                errors="replace"
            ) as file:

                return file.read()

        except OSError as error:

            print_error(str(error))
            return None

    @staticmethod
    def word_frequency(text):

        words = text.lower().split()

        cleaned = []

        for word in words:

            word = word.strip(
                ".,!?;:\"'()[]{}<>"
            )

            if word:
                cleaned.append(word)

        return Counter(cleaned)

    @staticmethod
    def display_frequency():

        text = safe_input("Enter text: ")

        frequency = TextTools.word_frequency(text)

        print_header("WORD FREQUENCY")

        for word, count in frequency.most_common(20):

            print(f"{word:25} {count}")


# ============================================================
# JSON UTILITIES
# ============================================================

class JSONTools:

    @staticmethod
    def validate_file(path):

        path = Path(path)

        print_header("JSON VALIDATION")

        try:

            with path.open(
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            print_success("Valid JSON.")

            print(
                f"Root type: {type(data).__name__}"
            )

            if isinstance(data, dict):

                print(
                    f"Keys: {len(data)}"
                )

                for key in data:

                    print(
                        f"  {key}: "
                        f"{type(data[key]).__name__}"
                    )

            elif isinstance(data, list):

                print(
                    f"Items: {len(data)}"
                )

        except json.JSONDecodeError as error:

            print_error(
                f"Invalid JSON at line "
                f"{error.lineno}, column {error.colno}"
            )

            print(error.msg)

        except OSError as error:

            print_error(str(error))

    @staticmethod
    def pretty_print(path):

        path = Path(path)

        try:

            with path.open(
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            print(
                json.dumps(
                    data,
                    indent=4,
                    ensure_ascii=False
                )
            )

        except Exception as error:

            print_error(str(error))


# ============================================================
# CSV UTILITIES
# ============================================================

class CSVTools:

    @staticmethod
    def inspect(path):

        path = Path(path)

        try:

            with path.open(
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as file:

                reader = csv.reader(file)

                rows = list(reader)

            print_header("CSV ANALYSIS")

            print(f"Rows          : {len(rows)}")

            if rows:

                print(
                    f"Columns       : {len(rows[0])}"
                )

                print("\nFirst rows:")

                for row in rows[:10]:

                    print(
                        " | ".join(
                            str(value) for value in row
                        )
                    )

        except Exception as error:

            print_error(str(error))


# ============================================================
# CALCULATOR
# ============================================================

class Calculator:

    @staticmethod
    def add(a, b):
        return a + b

    @staticmethod
    def subtract(a, b):
        return a - b

    @staticmethod
    def multiply(a, b):
        return a * b

    @staticmethod
    def divide(a, b):

        if b == 0:
            raise ZeroDivisionError(
                "Cannot divide by zero."
            )

        return a / b

    @staticmethod
    def power(a, b):
        return a ** b

    @staticmethod
    def modulo(a, b):

        if b == 0:
            raise ZeroDivisionError(
                "Modulo by zero."
            )

        return a % b

    @staticmethod
    def calculate():

        print_header("CALCULATOR")

        a = get_float("First number: ")
        b = get_float("Second number: ")

        print("\n1. Add")
        print("2. Subtract")
        print("3. Multiply")
        print("4. Divide")
        print("5. Power")
        print("6. Modulo")

        choice = get_integer(
            "\nOperation: ",
            1,
            6
        )

        try:

            if choice == 1:
                result = Calculator.add(a, b)

            elif choice == 2:
                result = Calculator.subtract(a, b)

            elif choice == 3:
                result = Calculator.multiply(a, b)

            elif choice == 4:
                result = Calculator.divide(a, b)

            elif choice == 5:
                result = Calculator.power(a, b)

            elif choice == 6:
                result = Calculator.modulo(a, b)

            print_success(f"Result: {result}")

        except Exception as error:

            print_error(str(error))


# ============================================================
# UNIT CONVERTER
# ============================================================

class UnitConverter:

    @staticmethod
    def convert_length(value, source, target):

        units = {
            "mm": 0.001,
            "cm": 0.01,
            "m": 1,
            "km": 1000,
            "inch": 0.0254,
            "ft": 0.3048,
            "mile": 1609.344
        }

        source = source.lower()
        target = target.lower()

        if source not in units or target not in units:
            raise ValueError("Unknown unit.")

        meters = value * units[source]

        return meters / units[target]

    @staticmethod
    def convert_weight(value, source, target):

        units = {
            "mg": 0.000001,
            "g": 0.001,
            "kg": 1,
            "ton": 1000,
            "lb": 0.45359237
        }

        source = source.lower()
        target = target.lower()

        if source not in units or target not in units:
            raise ValueError("Unknown unit.")

        kilograms = value * units[source]

        return kilograms / units[target]

    @staticmethod
    def menu():

        print_header("UNIT CONVERTER")

        print("1. Length")
        print("2. Weight")

        choice = get_integer(
            "\nSelect: ",
            1,
            2
        )

        value = get_float("Value: ")

        source = safe_input(
            "Source unit: "
        )

        target = safe_input(
            "Target unit: "
        )

        try:

            if choice == 1:

                result = UnitConverter.convert_length(
                    value,
                    source,
                    target
                )

            else:

                result = UnitConverter.convert_weight(
                    value,
                    source,
                    target
                )

            print_success(
                f"Result: {result:.8g} {target}"
            )

        except Exception as error:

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

        first = safe_input(
            "First date (YYYY-MM-DD): "
        )

        second = safe_input(
            "Second date (YYYY-MM-DD): "
        )

        try:

            a = datetime.strptime(
                first,
                "%Y-%m-%d"
            )

            b = datetime.strptime(
                second,
                "%Y-%m-%d"
            )

            difference = abs(
                (b - a).days
            )

            print_success(
                f"Difference: {difference} days"
            )

        except ValueError:

            print_error(
                "Invalid date format."
            )


# ============================================================
# DIRECTORY REPORT
# ============================================================

class DirectoryReport:

    @staticmethod
    def generate(directory):

        directory = Path(directory)

        if not directory.is_dir():
            print_error("Invalid directory.")
            return

        report = {
            "directory": str(directory.resolve()),
            "generated_at": datetime.now().isoformat(),
            "files": [],
            "directories": [],
            "errors": []
        }

        for item in directory.rglob("*"):

            try:

                if item.is_dir():

                    report["directories"].append(
                        str(item)
                    )

                elif item.is_file():

                    report["files"].append({
                        "name": item.name,
                        "path": str(item),
                        "size": item.stat().st_size,
                        "extension": item.suffix
                    })

            except OSError as error:

                report["errors"].append(
                    str(error)
                )

        output = DATA_DIR / "directory_report.json"

        with output.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        print_success(
            f"Report saved: {output}"
        )


# ============================================================
# NOTES SYSTEM
# ============================================================

class Notes:

    FILE = DATA_DIR / "notes.json"

    @staticmethod
    def load():

        if not Notes.FILE.exists():
            return []

        try:

            with Notes.FILE.open(
                "r",
                encoding="utf-8"
            ) as file:

                return json.load(file)

        except Exception:

            return []

    @staticmethod
    def save(notes):

        with Notes.FILE.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                notes,
                file,
                indent=4,
                ensure_ascii=False
            )

    @staticmethod
    def add():

        content = safe_input(
            "Enter note: "
        )

        if not content:
            print_warning("Empty note.")
            return

        notes = Notes.load()

        notes.append({
            "content": content,
            "created_at": datetime.now().isoformat()
        })

        Notes.save(notes)

        print_success("Note saved.")

    @staticmethod
    def display():

        notes = Notes.load()

        print_header("NOTES")

        if not notes:

            print_warning("No notes.")
            return

        for index, note in enumerate(notes, 1):

            print(
                f"{index}. {note['content']}"
            )

            print(
                color(
                    f"   {note['created_at']}",
                    Colors.GRAY
                )
            )

    @staticmethod
    def clear():

        Notes.save([])

        print_success("Notes cleared.")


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

            with TaskManager.FILE.open(
                "r",
                encoding="utf-8"
            ) as file:

                return json.load(file)

        except Exception:

            return []

    @staticmethod
    def save(tasks):

        with TaskManager.FILE.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                tasks,
                file,
                indent=4,
                ensure_ascii=False
            )

    @staticmethod
    def add():

        description = safe_input(
            "Task description: "
        )

        if not description:
            return

        tasks = TaskManager.load()

        tasks.append({
            "id": len(tasks) + 1,
            "description": description,
            "completed": False,
            "created_at": datetime.now().isoformat()
        })

        TaskManager.save(tasks)

        print_success("Task added.")

    @staticmethod
    def list_tasks():

        tasks = TaskManager.load()

        print_header("TASKS")

        if not tasks:

            print_warning("No tasks.")
            return

        for task in tasks:

            status = (
                "DONE"
                if task["completed"]
                else "PENDING"
            )

            print(
                f"{task['id']:4} | "
                f"{status:10} | "
                f"{task['description']}"
            )

    @staticmethod
    def complete():

        tasks = TaskManager.load()

        if not tasks:
            print_warning("No tasks.")
            return

        TaskManager.list_tasks()

        task_id = get_integer(
            "\nTask ID: ",
            1
        )

        for task in tasks:

            if task["id"] == task_id:

                task["completed"] = True

                TaskManager.save(tasks)

                print_success("Task completed.")

                return

        print_error("Task not found.")


# ============================================================
# STATISTICS
# ============================================================

class StatisticsTools:

    @staticmethod
    def calculate():

        print_header("STATISTICS")

        values = safe_input(
            "Numbers separated by spaces: "
        )

        try:

            numbers = [
                float(value)
                for value in values.split()
            ]

            if not numbers:

                print_warning("No numbers.")
                return

            print(f"Count      : {len(numbers)}")
            print(f"Sum        : {sum(numbers)}")
            print(f"Mean       : {statistics.mean(numbers)}")
            print(f"Median     : {statistics.median(numbers)}")
            print(f"Min        : {min(numbers)}")
            print(f"Max        : {max(numbers)}")
            print(f"Range      : {max(numbers) - min(numbers)}")

            if len(numbers) > 1:

                print(
                    f"Variance   : "
                    f"{statistics.variance(numbers)}"
                )

                print(
                    f"Std dev    : "
                    f"{statistics.stdev(numbers)}"
                )

        except Exception as error:

            print_error(str(error))


# ============================================================
# RANDOM UTILITIES
# ============================================================

class RandomTools:

    @staticmethod
    def random_number():

        import random

        print_header("RANDOM NUMBER")

        minimum = get_integer(
            "Minimum: "
        )

        maximum = get_integer(
            "Maximum: "
        )

        if minimum > maximum:

            print_error(
                "Minimum cannot exceed maximum."
            )

            return

        result = random.randint(
            minimum,
            maximum
        )

        print_success(
            f"Result: {result}"
        )

    @staticmethod
    def shuffle_text():

        import random

        text = safe_input(
            "Text: "
        )

        characters = list(text)

        random.shuffle(characters)

        print_success(
            "".join(characters)
        )


# ============================================================
# APPLICATION
# ============================================================

class Application:

    def __init__(self):

        Logger.info(
            f"{APP_NAME} started."
        )

    @staticmethod
    def show_menu():

        print_header(
            f"{APP_NAME} v{APP_VERSION}"
        )

        print(" 1. System information")
        print(" 2. File analysis")
        print(" 3. Directory analysis")
        print(" 4. File listing")
        print(" 5. File search")
        print(" 6. File hash")
        print(" 7. Duplicate detection")
        print(" 8. Text analysis")
        print(" 9. Word frequency")
        print("10. JSON validation")
        print("11. JSON pretty print")
        print("12. CSV analysis")
        print("13. Calculator")
        print("14. Unit converter")
        print("15. Date and time")
        print("16. Date difference")
        print("17. Directory report")
        print("18. Notes")
        print("19. Tasks")
        print("20. Statistics")
        print("21. Random number")
        print("22. Shuffle text")
        print("23. Export system info")
        print("24. Exit")

        print_line()

    def run(self):

        while True:

            clear_screen()

            self.show_menu()

            choice = safe_input(
                "Select an option: "
            )

            if choice == "1":

                SystemInfo.display()

            elif choice == "2":

                path = safe_input(
                    "File path: "
                )

                FileAnalyzer.analyze_file(
                    path
                )

            elif choice == "3":

                path = safe_input(
                    "Directory: "
                )

                FileAnalyzer.analyze_directory(
                    path
                )

            elif choice == "4":

                path = safe_input(
                    "Directory: "
                )

                FileAnalyzer.list_files(
                    path
                )

            elif choice == "5":

                directory = safe_input(
                    "Directory: "
                )

                query = safe_input(
                    "Search name: "
                )

                FileSearch.search(
                    directory,
                    query
                )

            elif choice == "6":

                path = safe_input(
                    "File path: "
                )

                HashTools.display_hash(
                    path
                )

            elif choice == "7":

                path = safe_input(
                    "Directory: "
                )

                DuplicateDetector.scan(
                    path
                )

            elif choice == "8":

                TextTools.analyze_text()

            elif choice == "9":

                TextTools.display_frequency()

            elif choice == "10":

                path = safe_input(
                    "JSON file: "
                )

                JSONTools.validate_file(
                    path
                )

            elif choice == "11":

                path = safe_input(
                    "JSON file: "
                )

                JSONTools.pretty_print(
                    path
                )

            elif choice == "12":

                path = safe_input(
                    "CSV file: "
                )

                CSVTools.inspect(
                    path
                )

            elif choice == "13":

                Calculator.calculate()

            elif choice == "14":

                UnitConverter.menu()

            elif choice == "15":

                DateTools.display()

            elif choice == "16":

                DateTools.difference()

            elif choice == "17":

                path = safe_input(
                    "Directory: "
                )

                DirectoryReport.generate(
                    path
                )

            elif choice == "18":

                self.notes_menu()

            elif choice == "19":

                self.tasks_menu()

            elif choice == "20":

                StatisticsTools.calculate()

            elif choice == "21":

                RandomTools.random_number()

            elif choice == "22":

                RandomTools.shuffle_text()

            elif choice == "23":

                SystemInfo.export()

            elif choice == "24":

                Logger.info(
                    "Application terminated."
                )

                print_success(
                    "Goodbye."
                )

                break

            else:

                print_error(
                    "Invalid option."
                )

            if choice != "24":

                pause()

    @staticmethod
    def notes_menu():

        while True:

            clear_screen()

            print_header("NOTES MANAGER")

            print("1. Add note")
            print("2. Show notes")
            print("3. Clear notes")
            print("4. Back")

            choice = safe_input(
                "\nSelect: "
            )

            if choice == "1":

                Notes.add()

            elif choice == "2":

                Notes.display()

            elif choice == "3":

                confirm = safe_input(
                    "Clear all notes? (yes/no): "
                )

                if confirm.lower() == "yes":

                    Notes.clear()

            elif choice == "4":

                return

            else:

                print_error(
                    "Invalid option."
                )

            pause()

    @staticmethod
    def tasks_menu():

        while True:

            clear_screen()

            print_header("TASK MANAGER")

            print("1. Add task")
            print("2. List tasks")
            print("3. Complete task")
            print("4. Back")

            choice = safe_input(
                "\nSelect: "
            )

            if choice == "1":

                TaskManager.add()

            elif choice == "2":

                TaskManager.list_tasks()

            elif choice == "3":

                TaskManager.complete()

            elif choice == "4":

                return

            else:

                print_error(
                    "Invalid option."
                )

            pause()


# ============================================================
# ENTRY POINT
# ============================================================

def main():

    try:

        application = Application()

        application.run()

    except KeyboardInterrupt:

        print()

        print_warning(
            "Interrupted by user."
        )

        Logger.warning(
            "Application interrupted."
        )

    except Exception as error:

        print_error(
            f"Unexpected error: {error}"
        )

        Logger.error(
            f"Unhandled exception: {error}"
        )


if __name__ == "__main__":
    main()