# STOCKLYTICS — Intelligent Inventory & Supply Chain Analytics System
Data Structures · IST Islamabad · Zarshad Khan, Imtiaz Hussain, Saad Awan

**C++ backend** (manual linked lists) + **Python / CustomTkinter GUI** (charts via Matplotlib + Pandas).

| Data structure | File | Used for |
|---|---|---|
| Singly linked list   | `backend/main.cpp` (Part 2)   | Products |
| Doubly linked list   | `backend/main.cpp` (Part 3)   | Stock transaction history (forward / backward view) |
| Circular linked list | `backend/main.cpp` (Part 4) | Suppliers (last node → first node, "Next supplier ▶") |
| Stack (optional)     | `ACTIVITY` in `backend/main.cpp` | Recent-actions feed |

## For the teacher: the linked-list code (pure C++, ONE file)
Everything is in `backend/main.cpp` (no header files), in clearly marked parts:
Part 1 records · Part 2 singly linked list · Part 3 doubly linked list · Part 4 circular linked list ·
Part 5 console demo · Part 6 engine for the GUI.
Each list uses plain `struct` nodes + pointers with add / search / update / delete / display.
Console demo (no GUI): `g++ backend/main.cpp -o demo` then `demo --demo`

## Requirements (one-time)
1. **Python 3.9+** (tick "Add to PATH" while installing; on Linux also `sudo apt install python3-tk`)
2. **A C++ compiler** – on Windows install MinGW-w64 / MSYS2 (`g++`) and add it to PATH.
   Check with `g++ --version` in the VS Code terminal.
3. Python packages:
   ```
   pip install -r requirements.txt
   ```

## Run
Open the folder in VS Code, then in the terminal:
```
python main.py
```
(or double-click `run.bat`). The first launch **automatically compiles** the C++ backend
(`backend/stockbackend.exe`) and creates sample data. Nothing else is needed.
If compile fails, run `build_backend.bat` (or `g++ -std=c++17 -O2 backend/main.cpp -o backend/stockbackend.exe`) to see the error.

## How GUI and backend connect
`main.py` starts `stockbackend.exe` as a child process and sends one command per line
(e.g. `PRODUCT_ADD<TAB>P001<TAB>...`); the C++ engine runs the linked-list operation, replies `OK/ERR` + rows + `END`,
and the GUI refreshes the table. All commands live in `Inventory::handle()` in `backend/main.cpp`.

## Features
Dashboard (KPIs, value-by-category, stock-in/out trend, health donut, recent activity) · Products CRUD + search ·
Suppliers CRUD + circular navigation · Stock-in/out with validation (insufficient stock, bad quantity, duplicate IDs,
missing records) · Reorder list with suggested quantities · Reports with CSV export.

## Data & reset
Records persist in `data/*.tsv`. Delete the `data` folder to reset to the sample data.

## Test cases to demo
- Add product with existing ID → "already exists" · quantity `-5` or `abc` → validation error
- Stock Out more than available → "Insufficient stock"
- Delete from an empty list / missing ID → clear message
- Stock Out until quantity ≤ reorder level → item appears on Reorder page and Dashboard
- Suppliers → "Next supplier ▶" repeatedly wraps from the last supplier to the first
