# 🚚 Object-Oriented Logistics Management System

A modular Python-based logistics and delivery optimization platform developed for **Object Based Programming (Fall 2026-27)** at Istanbul Esenyurt University.

## 🏗️ Architecture & Features

- **Stage 1 (Architecture):** Modular OOP structure (`models/`, `services/`, `tests/`, `docs/`), UML diagram, and base classes (`Package`, `Hub`, `Courier`, `Route`, `DeliverySystem`).
- **Stage 2 (Core OOP & Data):**
  - Immutable `Weight` value object with operator overloading (`+`, `-`, `<`, `<=`, `>`, `>=`, `==`).
  - Strict encapsulation (`@property`) and early input validation.
  - First-class `OperationLog` history for every state-changing action.
  - Multi-dimensional package filtering (status, destination, weight range, date range).
  - Iterative log-based calculations and monthly summary reports.
  - Safe external reference tariff loading (`data/tariffs.json`) with built-in fallback and Haversine distance calculation.
- **Stage 3 (Advanced Application):**
  - Abstract `BasePackage` with polymorphic subclasses (`StandardPackage`, `ExpressPackage`, `FragilePackage`).
  - Custom domain exceptions (`DuplicateTrackingError`, `CapacityExceededError`, `EntityNotFoundError`, `InvalidRouteError`, `PersistenceError`).
  - JSON persistence (`to_dict`/`from_dict`) with corrupt/missing file handling.
  - Dijkstra shortest-path routing, parameterized rule-based anomaly detection, and Top-3 analytics.
  - Minimal Flask web interface for CRUD, reporting, and analytics.

## 🚀 How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt