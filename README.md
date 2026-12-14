# STOCKLYTICS
### Intelligent Inventory & Supply Chain Analytics System

**Data Structures Semester Project | Institute of Space Technology (IST), Islamabad**

**Developed by:**
- Zarshad Khan
- Imtiaz Hussain
- Saad Awan

---

## 1. Project Overview

STOCKLYTICS is an intelligent inventory and supply chain management system designed to simplify product management, supplier tracking, stock transactions, and inventory analysis.

The system combines a **C++ backend** with a **Python-based graphical user interface (GUI)**. Its core operations demonstrate the practical implementation of fundamental data structures, particularly linked lists, in a real-world inventory management scenario.

The application also provides interactive dashboards, inventory reports, stock monitoring, and data visualization to support better inventory management and decision-making.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Backend | C++ (C++17) |
| Frontend / GUI | Python, CustomTkinter |
| Data Structures | Singly, Doubly, and Circular Linked Lists |
| Data Analysis | Pandas |
| Data Visualization | Matplotlib |
| Data Storage | TSV (Tab-Separated Values) |
| Communication | Python subprocess and line-based commands |
| Development Environment | Visual Studio Code |

## 3. Data Structures Implementation

A major objective of STOCKLYTICS is to demonstrate how data structures can solve practical inventory management problems.

| Data Structure | Implementation | Application |
|---|---|---|
| Singly Linked List | C++ | Product management |
| Doubly Linked List | C++ | Stock transaction history and forward/backward traversal |
| Circular Linked List | C++ | Supplier management and circular navigation |
| Stack | Only if implemented in the current source | Recent activity management |

### Implementation Details

All primary linked-list implementations are written in C++ using structures (`struct`), pointers, and dynamic memory management.

The implementation supports operations such as:
- Insertion
- Searching
- Updating
- Deletion
- Traversal and display

### Source Code Organization

The main C++ implementation is located in:

`backend/main.cpp`

The source code is organized into clearly marked sections:

1. Part 1 – Data Records
2. Part 2 – Singly Linked List
3. Part 3 – Doubly Linked List
4. Part 4 – Circular Linked List
5. Part 5 – Console Demonstration
6. Part 6 – Backend Engine for GUI Integration

This organization makes it easier to understand, test, and demonstrate the underlying data structures.

## 4. Key Features

### Dashboard
- Total inventory overview
- Key inventory performance indicators
- Inventory value by category
- Stock-in and stock-out trends
- Inventory health visualization
- Recent activity overview

### Product Management
- Add new products
- View product records
- Update product information
- Delete products
- Search products

### Supplier Management
- Add and manage suppliers
- View supplier records
- Update and delete supplier information
- Circular navigation between suppliers

### Stock Management
- Record stock-in transactions
- Record stock-out transactions
- Validate product quantities
- Prevent stock-out operations when available stock is insufficient
- Maintain transaction history

### Reorder Management
- Identify products requiring replenishment
- Monitor reorder levels
- Display suggested reorder quantities

### Reports and Analytics
- Generate inventory reports
- Analyze inventory information
- Visualize data through charts
- Export reports to CSV

## 5. System Architecture

STOCKLYTICS follows a two-layer application architecture.

**Frontend – Python / CustomTkinter**

The graphical interface allows users to interact with the system through dashboards, forms, tables, reports, and visualizations.

**Backend – C++**

The backend processes inventory commands and performs the core data structure operations.

**Communication Flow**

1. The Python application launches the compiled C++ backend as a child process.
2. Python sends commands to the backend through standard input.
3. The backend processes the requested operation using the relevant data structure.
4. The C++ engine returns operation results through standard output.
5. Python receives the response and updates the graphical interface.

The command-processing logic is implemented in `Inventory::handle()` inside `backend/main.cpp`.

## 6. Project Structure

```text
STOCKLYTICS/
│
├── backend/
│   └── main.cpp
│
├── data/
│   └── Local application data (generated at runtime)
│
├── main.py
├── backend_client.py
├── build_backend.bat
├── requirements.txt
├── run.bat
├── run.sh
├── README.md
└── .gitignore
```

## 7. System Requirements

Before running STOCKLYTICS, ensure that the following software is installed:

- Python 3.9 or later
- A C++17-compatible compiler (G++ recommended)
- Visual Studio Code (recommended)
- Required Python packages

### Install a C++ Compiler

On Windows, install MinGW-w64 or MSYS2 and configure G++ in your system PATH.

Verify the installation:

```bash
g++ --version
```

### Install Python Dependencies

Open the project directory in the terminal and run:

```bash
pip install -r requirements.txt
```

## 8. Installation and Execution

### Step 1: Clone the Repository

```bash
git clone https://github.com/zarshad-khan/STOCKLYTICS.git
```

### Step 2: Open the Project

```bash
cd STOCKLYTICS
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python main.py
```

Alternatively, on Windows, run:

```bash
run.bat
```

The application is designed to compile the C++ backend automatically on its first launch and initialize sample data if that functionality is enabled in the application code.

### Manual Backend Compilation

If automatic compilation fails, use:

```bash
g++ -std=c++17 -O2 backend/main.cpp -o backend/stockbackend.exe
```

You can also execute the provided build script:

```bash
build_backend.bat
```

## 9. Data Storage and Management

The application stores its local records in TSV (Tab-Separated Values) files under the `data/` directory.

These files support persistent storage of:
- Products
- Suppliers
- Transactions
- Activity records

Local application records are kept separate from the public source-code repository.

If automatic sample-data initialization is supported, deleting the local data files can be used to reset the application.

## 10. Testing and Demonstration Scenarios

The following scenarios can be used to demonstrate system functionality and input validation.

| Test Scenario | Expected Result |
|---|---|
| Add a product with an existing ID | Duplicate ID validation message |
| Enter a negative quantity | Quantity validation error |
| Enter non-numeric quantity | Invalid input message |
| Stock out more than available quantity | Insufficient stock message |
| Search for a missing product | Appropriate not-found message |
| Delete a missing record | Clear error or not-found message |
| Stock reaches reorder level | Product appears in reorder list |
| Navigate beyond the last supplier | Circular navigation returns to the first supplier |

## 11. Academic Objectives

This project demonstrates the practical application of data structures and programming concepts in software development.

The primary learning objectives include:

- Understanding linked-list operations and pointer manipulation.
- Implementing dynamic data structures in C++.
- Applying singly, doubly, and circular linked lists to real-world problems.
- Integrating a C++ backend with a Python GUI.
- Developing an interactive desktop application.
- Applying basic inventory analytics and data visualization.
- Practicing modular programming, testing, and debugging.

## 12. Project Information

| Detail | Information |
|---|---|
| Project Name | STOCKLYTICS |
| Project Type | Data Structures Semester Project |
| Institution | Institute of Space Technology (IST), Islamabad |
| Backend Language | C++ |
| GUI Language | Python |
| Repository | https://github.com/zarshad-khan/STOCKLYTICS |

---

**STOCKLYTICS — Smarter Inventory Management Through Data Structures and Analytics.**