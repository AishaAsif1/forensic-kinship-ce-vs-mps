# CNG465 – Semester Project Phase 1
**Name:** Aisha Asif Salar Amir Rida Faiez  
 

## Overview
This project implements a generic family tree representation and a kinship
analysis system in Python. The system can determine family relationships
between any two individuals in a given family tree.

## Project Structure
- `kinship/family_tree.py` – Core data structures and traversal logic
- `analyze_family_tree.py` – Relationship extraction logic
- `family*_config.py` – Family tree configurations
- `tests/` – Pytest-based verification and validation tests

## Supported Relationships
- Parent / Child
- Full siblings
- Grandparent / Grandchild
- Uncle / Aunt / Niece / Nephew
- First cousins
- First cousins once removed
- Second cousins
- Unrelated / Unrecognized

## Testing
All components were tested using pytest:
```bash
pytest tests/
