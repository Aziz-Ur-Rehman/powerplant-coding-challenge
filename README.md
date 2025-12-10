# ⚡ Powerplant Coding Challenge

Welcome to the **Powerplant Coding Challenge**. This project implements an optimal power production planning algorithm that dispatches powerplants based on merit order and cost efficiency while respecting operational constraints.

For the full description of the assignment, please read the **TASK.md** file.

---

## 📋 Table of Contents

- [About the Algorithm](#-about-the-algorithm)
- [Prerequisites](#-prerequisites)
- [Installation & Running](#-installation--running)
  - [Option 1: Local Installation with Poetry](#-option-1-local-installation-with-poetry-recommended)
  - [Option 2: Docker](#-option-2-docker)
- [API Access](#-api-access)
- [VS Code Development](#-vs-code-development)

---

## 🧮 About the Algorithm

This implementation computes the optimal production plan using a **strict merit-order + combinatorial subset selection** algorithm, fully aligned with the challenge requirements.

### **Algorithm Steps:**

1. **Compute marginal cost per MWh** for each powerplant
   - **Gas turbine cost** = (gas price / efficiency) + CO₂ cost
   - **Turbojet cost** = kerosene price / efficiency
   - **Wind turbine cost** = 0 (free fuel)

2. **Wind turbines operate in ON/OFF mode** (no curtailing)
   - If **ON** → power output = pmax × wind%
   - If **OFF** → power output = 0

3. **Evaluate all ON/OFF combinations of wind turbines**
   - Reject configurations where total wind production > load demand

4. **Try all subsets of dispatchable plants** (gas/turbojet)
   - Validate that pmin ≤ required load ≤ pmax for selected subset
   - Allocate power while respecting pmin/pmax constraints
   - Fill remaining load greedily using marginal cost ordering (cheapest first)
   - Adjust final rounding to hit load demand **exactly**

5. **Return the optimal production plan**
   - Respects all technical constraints (pmin, pmax, efficiency)
   - Minimizes total generation cost
   - Ensures load is met precisely

---

## 🔧 Prerequisites

- **Python 3.11+**
- **[Poetry](https://python-poetry.org/)** (for dependency & virtualenv management)
- **OR Docker + Docker Compose** (for containerized deployment)

---

## 🚀 Installation & Running

### 🐍 Option 1: Local Installation with Poetry 

#### 1. Install Poetry

If you don't have Poetry installed, follow the official installation guide:
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

Make sure `poetry` is on your PATH (usually `~/.local/bin`).

#### 2. Install Dependencies

From the project root directory (where `pyproject.toml` is located):
```bash
poetry install
```

This will create and manage a virtual environment for the project and install all required dependencies.

#### 3. Run the API Server

Start the FastAPI application using Poetry (runs Uvicorn):
```bash
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8888 --reload
```

The API will be available at: **http://localhost:8888**

---

### 🐳 Option 2: Docker

**Using Docker:**
```bash
docker build -t powerplant-api .
docker run -p 8888:8888 powerplant-api
```

**Using Docker Compose:**
```bash
docker-compose up powerplant-api
```

---

## 🌐 API Access

### Base URL
```
http://localhost:8888
```

### Interactive Documentation

- **Swagger UI:** [http://localhost:8888/docs](http://localhost:8888/docs)