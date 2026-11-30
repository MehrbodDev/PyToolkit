# Terminal Utility Suite

A Python-based command-line application that brings together practical tools for file management, text analysis, data processing, calculations, and everyday productivity.

## Overview

**Terminal Utility Suite** is a lightweight terminal application designed to provide multiple utilities through a single interactive menu.

It is built with Python's standard library and does not require third-party packages.

## Features

The application currently provides 24 menu options:

| # | Feature | Description |
|---:|---|---|
| 1 | System Information | Display operating system, architecture, processor, and Python information |
| 2 | File Analysis | Inspect file properties, size, extension, and text statistics |
| 3 | Directory Analysis | Analyze directory contents, file sizes, and extensions |
| 4 | File Listing | List files and directories with their sizes |
| 5 | File Search | Search for files and directories by name |
| 6 | File Hash | Calculate MD5, SHA-1, SHA-256, and SHA-512 hashes |
| 7 | Duplicate Detection | Identify duplicate files by comparing SHA-256 hashes |
| 8 | Text Analysis | Count characters, words, lines, and sentences |
| 9 | Word Frequency | Analyze word frequency in text |
| 10 | JSON Validation | Validate JSON files and inspect their root structure |
| 11 | JSON Pretty Print | Display formatted JSON content |
| 12 | CSV Analysis | Inspect CSV files and preview their contents |
| 13 | Calculator | Perform basic arithmetic operations |
| 14 | Unit Converter | Convert length and weight units |
| 15 | Date and Time | Display local date and time information |
| 16 | Date Difference | Calculate the number of days between two dates |
| 17 | Directory Report | Generate a JSON report of directory contents |
| 18 | Notes | Create, view, and clear saved notes |
| 19 | Task Manager | Add, list, and complete tasks |
| 20 | Statistics | Calculate descriptive statistics for numerical data |
| 21 | Random Number | Generate a random integer within a specified range |
| 22 | Shuffle Text | Randomly rearrange characters in a text string |
| 23 | Export System Info | Export system information to a JSON file |
| 24 | Exit | Close the application |

## Requirements

- Python 3.10 or later
- A terminal or command-line environment
- No external Python dependencies

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/MehrbodDev/PyToolkit.git
```

### 2. Open the project directory

```bash
cd PyToolkit
```

### 3. Run the application

```bash
python toolkit.py
```

On systems where Python 3 is invoked using `python3`:

```bash
python3 toolkit.py
```

## Project Structure

```text
PyToolkit/
│
├── toolkit.py
├── .gitignore
│
└── .github/
    └── ISSUE_TEMPLATE/
```

The application automatically creates its runtime directories when it starts.

```text
PyToolkit/
│
├── data/
│   ├── notes.json
│   ├── tasks.json
│   ├── system_information.json
│   └── directory_report.json
│
└── logs/
    └── application.log
```

These runtime files are generated locally and are not intended to be committed to the repository.

## Data and Privacy

- Notes and tasks are stored locally in JSON files.
- Application logs are stored locally.
- System information exports may contain device details, including the hostname and current working directory.
- Review generated reports before sharing them publicly.
- The application does not require third-party packages.

## Limitations

- The application is menu-driven and runs in a terminal.
- The calculator supports basic arithmetic rather than full mathematical expressions.
- Text shuffling rearranges individual characters.
- Duplicate detection reports matching files; it does not delete them.

## Contributing

Contributions, bug reports, and feature suggestions are welcome.

1. Fork the repository.
2. Create a new branch for your changes.
3. Make and test your changes.
4. Submit a pull request.

For bugs or feature requests, use the repository's GitHub Issues section.

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.

---

**Repository:** [MehrbodDev/PyToolkit](https://github.com/MehrbodDev/PyToolkit)
