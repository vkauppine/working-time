# WorkTime CLI

A simple and intuitive command-line application for tracking your working hours. Built with Python, featuring persistent storage and beautiful terminal output.

## Features

- **Simple login/logout workflow** - Start and end work sessions with a single command
- **Manual time entries** - Add past work sessions with custom start/end times
- **Flexible reporting** - View daily, weekly, and monthly summaries
- **Persistent storage** - All data saved locally in JSON format
- **Beautiful output** - Colorful tables and formatted displays using Rich library
- **Session management** - Automatic detection of active sessions to prevent double login

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Install from source

1. Clone or download this repository:
```bash
cd working-time
```

2. Install the package:
```bash
pip install -e .
```

This will install the `worktime` command globally on your system.

### Verify installation

```bash
worktime --version
```

## Quick Start

### Basic workflow

1. **Start your work day:**
```bash
worktime login
```

2. **Check your current status:**
```bash
worktime status
```

3. **End your work day:**
```bash
worktime logout
```

4. **View today's summary:**
```bash
worktime summary
```

### Add a manual entry

If you forgot to log in/out, you can add entries manually:

```bash
worktime add 09:00 17:30
```

Add an entry for a specific date:

```bash
worktime add 09:00 17:30 --date 2026-02-03
```

### Edit or delete entries

If you need to correct a mistake:

```bash
# List sessions with IDs
worktime list --show-id

# Edit a session's times
worktime edit 6a716ff8 09:00 17:00

# Delete a session
worktime delete 6a716ff8
```

## Command Reference

### `worktime login`

Start a new work session. Records the current time as the start of your work day.

**Example:**
```bash
$ worktime login
✓ Logged in successfully
  Started at: 09:00
```

**Edge case:** If you're already logged in, it will warn you:
```bash
$ worktime login
⚠ Already logged in since 09:00
```

### `worktime logout`

End the current work session. Records the current time as the end and calculates duration.

**Example:**
```bash
$ worktime logout
✓ Logged out successfully
  Started at: 09:00
  Ended at: 17:30
  Duration: 8h 30m
```

### `worktime status`

Show current session status and today's total time.

**Example:**
```bash
$ worktime status
Current Status

● Active session
  Started at: 09:00
  Elapsed: 2h 15m

Today's Total: 2h 15m
  Completed sessions: 0
```

### `worktime add <start> <end> [--date DATE]`

Add a manual time entry for past sessions.

**Arguments:**
- `start` - Start time in HH:MM format (e.g., 09:00)
- `end` - End time in HH:MM format (e.g., 17:30)

**Options:**
- `--date, -d` - Date for the entry in YYYY-MM-DD format (defaults to today)

**Examples:**
```bash
# Add entry for today
$ worktime add 09:00 17:30
✓ Manual entry added successfully
  Date: 2026-02-04
  Time: 09:00 - 17:30
  Duration: 8h 30m

# Add entry for specific date
$ worktime add 09:00 17:30 --date 2026-02-03
```

### `worktime list [--limit N] [--show-id]`

List recent work sessions in a table format.

**Options:**
- `--limit, -n` - Number of sessions to show (default: 10)
- `--show-id` - Display session IDs (needed for edit/delete commands)

**Examples:**
```bash
# List recent sessions
$ worktime list --limit 5
┏━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━┳━━━━━━━━━━┓
┃ Date       ┃ Start ┃ End   ┃ Duration ┃
┡━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━╇━━━━━━━━━━┩
│ 2026-02-04 │ 09:00 │ 17:30 │ 8h 30m   │
│ 2026-02-03 │ 09:15 │ 17:45 │ 8h 30m   │
└────────────┴───────┴───────┴──────────┘

# Show session IDs for editing/deleting
$ worktime list --show-id
┏━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━┳━━━━━━━━━━┓
┃ ID       ┃ Date       ┃ Start ┃ End   ┃ Duration ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━╇━━━━━━━━━━┩
│ 6a716ff8 │ 2026-02-04 │ 09:00 │ 17:30 │ 8h 30m   │
│ 14c83d2d │ 2026-02-03 │ 09:15 │ 17:45 │ 8h 30m   │
└──────────┴────────────┴───────┴───────┴──────────┘
```

### `worktime edit <session-id> <start> <end>`

Edit a work session's start and end times. You can use the first 8 characters of the session ID.

**Arguments:**
- `session-id` - Session ID (get from `worktime list --show-id`)
- `start` - New start time in HH:MM format
- `end` - New end time in HH:MM format

**Example:**
```bash
$ worktime edit 6a716ff8 09:00 17:00

Current:
  Date: 2026-02-04
  Time: 08:30 - 18:00
  Duration: 9h 30m

New:
  Date: 2026-02-04
  Time: 09:00 - 17:00
  Duration: 8h

Apply these changes? [y/N]: y
✓ Session updated successfully
```

### `worktime delete <session-id>`

Delete a work session by its ID. You can use the first 8 characters of the session ID.

**Arguments:**
- `session-id` - Session ID (get from `worktime list --show-id`)

**Example:**
```bash
$ worktime delete 6a716ff8

About to delete:
  Date: 2026-02-04
  Time: 08:30 - 18:00
  Duration: 9h 30m

Are you sure you want to delete this session? [y/N]: y
✓ Session deleted successfully
```

### `worktime summary [OPTIONS]`

Show time summaries with various granularities.

**Options:**
- `--weekly, -w` - Show weekly summary
- `--monthly, -m YYYY-MM` - Show monthly summary for specific month

**Examples:**

**Daily summary (default):**
```bash
$ worktime summary
Daily Summary - 2026-02-04

┏━━━━━━━┳━━━━━━━┳━━━━━━━━━━┓
┃ Start ┃ End   ┃ Duration ┃
┡━━━━━━━╇━━━━━━━╇━━━━━━━━━━┩
│ 09:00 │ 12:00 │ 3h       │
│ 13:00 │ 17:30 │ 4h 30m   │
└───────┴───────┴──────────┘

Total: 7h 30m
Sessions: 2
```

**Weekly summary:**
```bash
$ worktime summary --weekly
Weekly Summary
2026-02-03 to 2026-02-09

┏━━━━━━━━━━━━┳━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┓
┃ Date       ┃ Day ┃ Sessions ┃ Duration ┃
┡━━━━━━━━━━━━╇━━━━━╇━━━━━━━━━━╇━━━━━━━━━━┩
│ 2026-02-03 │ Mon │ 2        │ 8h 30m   │
│ 2026-02-04 │ Tue │ 1        │ 7h 30m   │
│ 2026-02-05 │ Wed │ -        │ -        │
└────────────┴─────┴──────────┴──────────┘

Total: 16h
Working Days: 2
Daily Average: 8h
```

**Monthly summary:**
```bash
$ worktime summary --monthly 2026-02
Monthly Summary - 2026-02

┏━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┓
┃ Date            ┃ Sessions ┃ Duration ┃
┡━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━┩
│ 2026-02-03 (Mon)│ 2        │ 8h 30m   │
│ 2026-02-04 (Tue)│ 1        │ 7h 30m   │
└─────────────────┴──────────┴──────────┘

Total: 16h
Working Days: 2
Daily Average: 8h
```

## Data Storage

All work session data is stored locally in JSON format at:

- **Windows:** `C:\Users\<username>\.worktime\data.json`
- **macOS/Linux:** `~/.worktime/data.json`

The data file is created automatically on first use. You can back up this file to preserve your work history.

### Data format

```json
{
  "sessions": [
    {
      "id": "uuid",
      "start_time": "2026-02-04T09:00:00",
      "end_time": "2026-02-04T17:30:00",
      "duration_minutes": 510,
      "status": "completed"
    }
  ]
}
```

## Troubleshooting

### Command not found

If you get "command not found" after installation:

1. Make sure pip install location is in your PATH
2. Try running with: `python -m worktime.cli` instead of `worktime`
3. On Windows, you may need to add `%APPDATA%\Python\Scripts` to your PATH

### Already logged in error

If you see "Already logged in" but you're sure you logged out:

1. Check your status: `worktime status`
2. If there's a stuck active session, you can manually edit `~/.worktime/data.json` and change the status from "active" to "completed"

### Invalid time format

Time entries must be in 24-hour format HH:MM:
- ✓ Correct: `09:00`, `17:30`, `08:45`
- ✗ Wrong: `9:00`, `5:30 PM`, `0900`

### Data file location

To find where your data is stored:

- Windows: `echo %USERPROFILE%\.worktime\data.json`
- macOS/Linux: `echo ~/.worktime/data.json`

## Development

### Project structure

```
working-time/
├── README.md
├── requirements.txt
├── setup.py
├── .gitignore
└── worktime/
    ├── __init__.py
    ├── cli.py           # CLI commands
    ├── core.py          # Business logic
    ├── storage.py       # Data persistence
    ├── models.py        # Data models
    ├── utils.py         # Helper functions
    └── config.py        # Configuration
```

### Running tests

To test the application manually:

1. Login and logout:
```bash
worktime login
worktime logout
```

2. Add a manual entry:
```bash
worktime add 09:00 17:30
```

3. Check summaries:
```bash
worktime summary
worktime summary --weekly
worktime summary --monthly 2026-02
```

## License

MIT License - feel free to use and modify as needed.

## Contributing

This is a simple personal project, but suggestions and improvements are welcome!
