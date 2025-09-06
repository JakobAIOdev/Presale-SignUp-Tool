# The Weeknd Tour Presale Signup Tool

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

A sophisticated command-line utility for signing up multiple email addresses to The Weeknd tour presale. Features a beautiful terminal interface, real-time progress tracking, and robust error handling.

## ✨ Features

- **Rich Terminal Interface** - Stylish ASCII art, progress bars, and tables
- **Direct API Integration** - Communicates directly with The Weeknd's presale system
- **Intelligent Error Handling** - Automatic retries and fallback endpoints
- **Real-time Progress Tracking** - Live statistics of successful and failed signups
- **Flexible Configuration** - Customizable via command-line arguments
- **macOS App Bundle** - Create a double-clickable application

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/theweeknd-presale-tool.git
cd theweeknd-presale-tool

# Run the installer
./install.sh
```

### Basic Usage

```bash
# Run with default settings
./run-presale.sh

# Test mode (faster, doesn't modify email files)
./run-presale.sh --test-mode
```

## 📋 Email Configuration

Create an `emails.txt` file with one email address per line:

```
example1@example.com
example2@example.com
example3@example.com
```

## 🔧 Advanced Configuration

```
usage: presale.py [-h] [-e EMAILS] [-s SUCCESS_FILE] [-f FAILED_FILE] [-c COUNTRY]
                  [-i {6,9,4,5,1}] [--min-delay MIN_DELAY] [--max-delay MAX_DELAY]
                  [--max-retries MAX_RETRIES] [--verbose] [--test-mode]
```

### Common Options

| Option | Description | Default |
|--------|-------------|---------|
| `--emails` | Path to email list file | `emails.txt` |
| `--country` | Country code for presale | `DE` |
| `--form-id` | Regional form ID | `6` (EU/UK) |
| `--min-delay` | Minimum seconds between requests | `30` |
| `--max-delay` | Maximum seconds between requests | `60` |
| `--test-mode` | Run with faster delays for testing | `False` |

### Examples

```bash
# Sign up for Paris presale
./run-presale.sh --form-id 9 --country FR

# US/Canada presale with custom delays
./run-presale.sh --form-id 1 --country US --min-delay 20 --max-delay 45
```

## 🍎 macOS Application

Create a double-clickable app (macOS only):

```bash
./create_app.sh
```

This generates `WeekndPresale.app` that can be launched like any other macOS application.

<img width="967" height="406" alt="image" src="https://github.com/user-attachments/assets/7572498e-bf00-49da-8cb1-25559b5cc921" />


## 📈 Form IDs By Region

| Region | Form ID |
|--------|---------|
| EU/UK | 6 |
| Paris | 9 |
| US/Canada | 1 |
| Mexico | 4 |
| Brazil | 5 |

## 📜 License

MIT License

## 🔗 Acknowledgements

- [Rich](https://github.com/Textualize/rich) - Terminal formatting
- [Requests](https://requests.readthedocs.io/) - HTTP client

---

⚠️ Disclaimer: This tool is provided for educational purposes only. Use responsibly and in accordance with terms of service for all websites.
