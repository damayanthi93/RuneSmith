# RuneSmith – Fantasy Quest Generator

RuneSmith is a local, offline fantasy quest-generation web application for tabletop Game Masters. It uses Python templates and random selection to create unique quests from a selected theme and difficulty.

## Project Objectives

- Give Game Masters a fast way to create varied, usable tabletop quests.
- Keep quest generation fully local and independent of external AI APIs.
- Separate generation logic, request validation, API routing, and frontend behavior.
- Demonstrate clean Python, FastAPI, Pydantic, Pytest, and vanilla JavaScript practices.

## Features

- Five predefined themes: Forest, Heist, Dragon, Dungeon, and Mystery
- Five difficulty levels with matching challenge language
- Rich randomized quests with theme-specific openings, contacts, stakes,
  objectives, challenges, twists, and rewards
- Strict request validation with user-friendly HTTP 400 errors
- In-memory storage of the latest generated quests
- Newest-first recent quest list with a maximum of five entries
- Responsive dark medieval interface with parchment-inspired quest cards
- Vanilla JavaScript frontend using `fetch()`
- No database and no external AI API

## Technology Stack

- **Backend:** Python 3, FastAPI, Pydantic, Uvicorn
- **Frontend:** HTML, CSS, Vanilla JavaScript
- **Testing:** Pytest, FastAPI TestClient
- **Storage:** Process-local Python list

## Project Structure

```text
RuneSmith/
├── main.py                 # FastAPI app, endpoints, error handling, storage
├── quest_generator.py      # Offline quest-generation business logic
├── schemas.py              # Pydantic request schema
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── .gitignore
├── tests/
│   ├── test_quest.py       # Quest-generator tests
│   └── test_api.py         # API endpoint tests
└── static/
    ├── index.html          # Web interface
    ├── style.css           # Responsive fantasy design
    └── script.js           # API communication and UI behavior
```

## Installation

Use Python 3.10 or newer. From the project directory:

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the Application

With the virtual environment active:

```bash
uvicorn main:app --reload
```

Open the frontend at:

```text
http://127.0.0.1:8000/static/index.html
```

The API health check is available at:

```text
http://127.0.0.1:8000/
```

Swagger documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### `GET /`

Returns a simple API-running message.

```json
{"message": "RuneSmith API is running."}
```

### `POST /generate-quest`

Generates and stores a quest.

Request:

```json
{"theme": "heist", "difficulty": 2}
```

Response:

```json
{
  "theme": "heist",
  "difficulty": 2,
  "quest": "The royal vault has opened..."
}
```

### `GET /last-quests`

Returns up to five quests in newest-first order.

```json
[
  {
    "theme": "dragon",
    "difficulty": 4,
    "quest": "..."
  }
]
```

## Input Validation

- `theme` must be exactly one of `forest`, `heist`, `dragon`, `dungeon`, or `mystery`.
- `difficulty` must be an integer from 1 through 5.
- Strings such as `"abc"`, decimals, booleans, null values, missing fields, and empty values are rejected.
- Invalid requests consistently return HTTP 400 rather than FastAPI's default 422.
- Unsupported themes display the supported theme list.
- Invalid difficulties display the allowed range.
- Empty or missing fields display a required-field message.

## Run Tests

```bash
pytest -v
```

The tests cover quest generation, exact required forest phrases, every theme, invalid generator inputs, valid API requests, HTTP 400 behavior, health checks, newest-first ordering, and the five-item history limit.

## Architecture and Design Decisions

- `quest_generator.py` contains independent, reusable generation logic.
- `schemas.py` contains Pydantic validation, keeping request rules separate.
- `main.py` contains FastAPI routing, HTTP error handling, and in-memory state.
- `static/` contains presentation code and uses relative API paths for local integration.
- `generate_quest()` uses standard-library `random` and theme-specific
  dictionaries of story elements, so it works without internet access.
- Quest history is inserted at the front of a list; `/last-quests` slices the first five entries.
- A custom `RequestValidationError` handler translates Pydantic errors into readable HTTP 400 responses.
- The frontend parses the labeled Objective, Challenge, and Reward sections from the generated description.

## Limitations

- Generated quest history exists only in memory.
- Restarting the Uvicorn server clears all stored quests.
- The application supports one process; multiple workers would have separate in-memory lists.
- The frontend requires the backend to be running and is served from `/static/index.html`.
- Quest generation is template-based rather than powered by a real AI model.

## AI Usage

**Antigravity:** Used for development assistance, code generation, implementation, and debugging.

**ChatGPT:** Used for requirement understanding, planning, technical guidance, and code review.

The developer reviewed, tested, understood, and modified the implementation. The project tests and local server checks described in this README were actually executed for final verification.
