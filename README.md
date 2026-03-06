# KARA — K.A.R. & Athena Holdings

A **desktop business management system** built with Python and Tkinter. Manages tasks, contacts, finances, goals, calendar, documents, portfolio projects, employees, inventory, and assets — all from a single application with a custom Greek Pantheon dark marble UI.

> Named after **K**ris, **A**shley, **R**achel & **A**thena (Greek Goddess of Wisdom & Strategic Warfare)

---

## Features

### Dashboard
- Financial snapshot with capital overview
- Active goals with progress tracking
- Current ventures summary
- Mission statement display
- Quick-access sidebar navigation

### Task Manager
- Create, edit, delete tasks with priorities (High / Medium / Low)
- Status tracking (Pending / In Progress / Completed)
- Filter by status and priority
- Task cards with visual priority indicators

### Contact Manager
- Full contact CRUD with search and filtering
- Contact categories (Client / Partner / Vendor / Personal)
- Quick-schedule meetings directly from a contact card
- Phone, email, company, and notes fields

### Financial Management
- **Weekly spreadsheets** — Track income and expenses per week (52 weeks)
- **Quarterly summaries** — Auto-calculated from weekly data
- **Yearly overview** — Full annual financial picture
- **Revenue & expense tracking** — Categorized transaction logging
- **CSV export** — Export financials to spreadsheet format
- **Currency formatting** — Clean financial display

### Calendar & Scheduling
- **Daily view** — Hour-by-hour schedule
- **Weekly view** — 7-day overview with meeting cards
- **Monthly view** — Full calendar grid with holiday markers
- **Meeting scheduler** — Create meetings with time, location, attendees, priority
- **US holiday integration** — Major holidays auto-marked on calendar
- Quick-add meetings from any calendar view

### Goal Tracking
- Goals with milestone sub-tasks
- Progress percentage calculation
- Status filtering (Active / Completed / On Hold)
- Emoji picker for goal icons
- Visual progress bars

### Portfolio Management
- Multiple project tabs with markdown editing
- Rename tabs dynamically
- Auto-save while typing
- Search across all portfolio projects
- PDF export capability
- Project evaluation criteria and lifecycle templates

### Document Management
- Import and track external files
- Open files in default system application
- Categorize documents (Report / Contract / Invoice / Proposal / Other)
- Search and filter by category

### Corporate Structure
- Company overview, governance, and organizational chart
- Vision & strategy documentation
- Markdown rendering with formatted display

### Operations
- Employee management (hire date, position, salary, department)
- Charity tracking (donations, causes)
- Inventory management (items, quantities, values)
- Asset tracking (type, value, condition, location)
- KPI tracking templates
- Risk management and decision-making frameworks

### Backup System
- **Auto-backup on exit** — Prompted when closing the app
- **Manual backups** — Create timestamped snapshots anytime
- **Restore from backup** — Roll back to any saved state
- **Backup cleanup** — Auto-manage old backups (keeps last 10)
- Full manifest with timestamps

### Print System
- Print any section (tasks, contacts, financial, goals, calendar, portfolio)
- Print preview window
- Direct-to-printer support

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.x |
| GUI Framework | Tkinter + ttk |
| Image Processing | Pillow (PIL) |
| Markdown Rendering | python-markdown |
| Data Storage | JSON + CSV files |
| Audio | winsound (Windows) |
| OS | Windows (primary) |

---

## Project Structure

```
KARA/
├── app/
│   ├── main.py                  # Main application (9,300+ lines)
│   ├── icon.ico                 # App icon
│   ├── logo.png                 # Logo asset
│   └── marble_bg.png            # Custom background texture
├── calendar/                    # Meeting data (JSON)
├── contacts/                    # Contact records (JSON)
├── corporate-structure/         # Company docs (Markdown)
├── documents/                   # Document tracker + imported files
├── financial/                   # Spreadsheet data, templates (JSON + CSV)
├── goals/                       # Goal tracking data (JSON)
├── operations/                  # Employees, inventory, assets, KPIs
├── portfolio/                   # Project markdown files + metadata
├── sounds/                      # Startup sound effects
├── strategic/                   # Business strategy docs (Markdown)
├── tasks/                       # Task data (JSON)
├── ventures/                    # Venture tracking (JSON)
├── backups/                     # Timestamped backup snapshots (gitignored)
├── launch_app.bat               # Windows launcher
├── start.bat                    # Quick start script
└── requirements.txt             # Python dependencies
```

---

## Quick Start

```bash
# Clone the repo
git clone https://github.com/krisschumacher365-ctrl/KARA.git
cd KARA

# Create virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install pillow markdown

# Run the app
python app/main.py
```

Or just double-click **`launch_app.bat`** on Windows.

---

## Data Storage

All data is stored locally in JSON and CSV files — no external database required. The app reads and writes directly to the project folders, making it fully portable and easy to back up.

---

## Custom UI Theme

The app features a **Greek Pantheon dark marble aesthetic** with:
- Deep glossy dark backgrounds
- Gold and bronze accent colors
- Custom marble texture backgrounds
- Hover effects and card-based layouts
- Consistent typography throughout

---

## Stats

- **9,300+ lines** of Python
- **170+ methods** across the application
- **15+ data modules** (tasks, contacts, finance, goals, calendar, etc.)
- **3 calendar views** (daily, weekly, monthly)
- **Built-in backup/restore** system
- **Zero external database** — pure file-based storage

---

## License

MIT

---

*Built by Kriss — a personal business management tool turned portfolio project*
