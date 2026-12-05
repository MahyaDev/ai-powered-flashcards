# AI-Powered Flashcards

<p align="left">
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/MySQL-4479A1?style=flat-square&logo=mysql&logoColor=white" alt="MySQL">
  <img src="https://img.shields.io/badge/Pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="Pytest">
  <a href="https://github.com/MahyaDev/ai-powered-flashcards/actions/workflows/tests.yml">
  <img src="https://github.com/MahyaDev/ai-powered-flashcards/actions/workflows/tests.yml/badge.svg" alt="Tests">
</a>
</p>

A Python-based flashcard application built with SQLAlchemy 2.0 and MySQL.

The current development phase focuses on database models, database connectivity, and automated testing. AI-powered features are planned for future development.

## Table of Contents

- [Project Structure](#project-structure)
- [Setup](#setup)
- [Running the Tests](#running-the-tests)

## Project Structure

```text
ai-powered-flashcards/
│
├── src/
│   └── flashcards/
│       ├── __init__.py
│       │
│       ├── models/
│       │   ├── __init__.py
│       │   └── models.py
│       │
│       └── database/
│           ├── __init__.py
│           └── connection.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_models.py
│
├── .env.example
├── .gitignore
├── LICENSE
├── pyproject.toml
└── README.md
```

## Setup

Requires Python 3.11+ and MySQL.

### 1. Clone the repository and install the project

```bash
git clone https://github.com/MahyaDev/ai-powered-flashcards.git
cd ai-powered-flashcards
python -m venv .venv
```

Activate the virtual environment:

```bash
# Linux / macOS
source .venv/bin/activate
```

```powershell
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

```bat
REM Windows (Command Prompt)
.venv\Scripts\activate.bat
```

Install the project and its development dependencies:

```bash
pip install -e ".[dev]"
```

### 2. Configure the database

Create a MySQL database (for example, `flashcards`).

Copy the example environment file:

```bash
# Linux / macOS
cp .env.example .env
```

```powershell
# Windows (PowerShell)
Copy-Item .env.example .env
```

Edit `.env` and configure your database connection:

```dotenv
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/flashcards
TEST_DATABASE_URL=mysql+pymysql://user:password@localhost:3306/flashcards_test
SQL_ECHO=false
```

- `DATABASE_URL` is used for the application's main database.
- `TEST_DATABASE_URL` is used exclusively for automated tests.

Create both databases in MySQL before using them.

**Important:** Use a separate database for testing. The test fixtures create and drop database tables during the test session. Do not point `TEST_DATABASE_URL` to your development database.

Special characters in the password must be URL-encoded (e.g., `@` becomes `%40`).

### 3. Create the database tables

After configuring the database connection, run:

```bash
python -c "from flashcards.database.connection import init_db; init_db()"
```

## Running the Tests

Tests use MySQL and require a running MySQL server and a separately configured test database.

Make sure `TEST_DATABASE_URL` is configured in your environment or `.env` file, then run:

```bash
pytest
```

The test fixtures manage the test database tables and isolate individual tests using transactions.