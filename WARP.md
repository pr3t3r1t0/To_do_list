# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

A Streamlit-based project management application (Gestor de Proyectos) that allows users to organize tasks within multiple projects. The app features a JSON-based persistence layer, interactive visualizations using Plotly, and a clean web interface.

## Environment Setup

### Virtual Environment
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

## Common Commands

### Running the Application
```bash
# Run the Streamlit app (from project root)
streamlit run app.py

# Run with custom port
streamlit run app.py --server.port 8502

# Run with auto-reload on file changes (default behavior)
streamlit run app.py
```

### Development
```bash
# Check installed packages
pip list

# Update requirements.txt after adding new dependencies
pip freeze > requirements.txt
```

## Architecture

### Data Model

The application uses a hierarchical JSON structure stored in `projects.json`:

```
{
  "projects": [
    {
      "id": int,
      "name": string,
      "created_at": ISO timestamp,
      "tasks": [
        {
          "id": int,
          "text": string,
          "completed": boolean,
          "due_date": ISO date or null,
          "priority": "Alta" | "Media" | "Baja",
          "created_at": ISO timestamp
        }
      ]
    }
  ]
}
```

### Core Components

#### Data Persistence (`app.py`)
- **`load_data()`**: Loads project data from `projects.json`, handles legacy data migration from `tasks.json`
- **`save_data(data)`**: Persists current state to `projects.json` with UTF-8 encoding
- **`migrate_legacy_data(data)`**: One-time migration that converts old `tasks.json` format to new project-based structure, creates a "General" project if needed, and backs up the legacy file as `tasks.json.bak`

#### CRUD Operations
- **`add_project(projects, project_name)`**: Creates new project with auto-incremented ID
- **`add_task(projects, project_id, task_text, due_date, priority)`**: Adds task to specified project
- **`toggle_task(projects, project_id, task_id)`**: Toggles task completion status
- **`delete_task(projects, project_id, task_id)`**: Removes task from project

#### UI Layout
The application uses Streamlit's layout system:
- **Sidebar**: Project creation form and project list with progress indicators
- **Main area**: 
  - Project selector dropdown
  - Three-column metrics (Total Tasks, Completed Tasks, Progress %)
  - Plotly pie chart visualization
  - Expandable task creation form
  - Task list with status toggles and delete buttons

### Key Design Patterns

1. **Immediate Persistence**: Every mutation (add/delete/toggle) immediately calls `save_data()` followed by `st.rerun()` to refresh the UI with updated data

2. **ID Management**: Both projects and tasks use simple integer IDs based on list length + 1. IDs are scoped per-project for tasks

3. **Form-based Input**: Streamlit forms (`st.form()`) are used for data entry to batch input changes and prevent premature submission

4. **Legacy Data Migration**: The app checks for `tasks.json` on every load and migrates it once to the new format, ensuring backward compatibility

### State Management

Streamlit reruns the entire script on every interaction, so:
- No explicit session state is used
- Data is loaded fresh from `projects.json` on each rerun
- UI state (selected project, expanded forms) resets after mutations due to `st.rerun()`

### Visualization

Uses Plotly Express for interactive pie charts:
- Green (#2ecc71) for completed tasks
- Red (#e74c3c) for pending tasks
- Chart updates automatically based on selected project

## File Structure

```
.
├── app.py              # Main Streamlit application (all logic in single file)
├── projects.json       # Runtime data storage (auto-created)
├── tasks.json.bak      # Legacy backup (auto-created after migration)
├── requirements.txt    # Python dependencies
├── README.md          # User-facing documentation (Spanish)
├── .gitignore         # Excludes .venv, __pycache__, .bak files
└── .venv/             # Virtual environment (not versioned)
```

## Working with This Codebase

### Adding New Features

When extending functionality, consider:
- All UI and logic is in `app.py` - this is a single-file application
- Use `st.rerun()` after data mutations to refresh UI
- Add new fields to the data model by updating the JSON structure in `load_data()` or migration functions
- Priority levels are hardcoded as ["Alta", "Media", "Baja"] - update in the form if changing

### Data Schema Changes

To modify the data structure:
1. Update the relevant functions (`add_project`, `add_task`, etc.)
2. Create a migration function similar to `migrate_legacy_data()` if needed for existing data
3. Update `save_data()` if changing top-level structure
4. Test with existing `projects.json` to ensure compatibility

### UI Modifications

Streamlit components used:
- `st.columns()` for responsive layouts
- `st.form()` for grouped inputs
- `st.expander()` for collapsible sections
- `st.metric()` for statistics display
- `st.plotly_chart()` for visualizations
- `st.button()` with unique keys (format: `{action}_{project_id}_{task_id}`)

Button keys must be unique across the entire page to prevent Streamlit duplicate key errors.
