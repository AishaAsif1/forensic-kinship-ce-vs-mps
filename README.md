# 🧬 Forensic Kinship Analysis: CE vs MPS

A Python-based forensic genetics analysis system for identifying pedigree relationships and evaluating kinship evidence using **Capillary Electrophoresis (CE)** and **Massively Parallel Sequencing (MPS)** STR profiles.

The project combines **graph algorithms, pedigree modelling, forensic genetics, population allele frequencies, and likelihood-ratio calculations** to compare how CE and MPS perform in kinship analysis.

---

## 📌 Project Overview

Forensic kinship analysis aims to determine how strongly DNA evidence supports a proposed biological relationship between two individuals.

This project performs two major tasks:

1. **Determine the known relationship between two individuals from a pedigree**
2. **Calculate and compare kinship likelihood ratios using CE and MPS DNA profiles**

The overall workflow is:

```text
Pedigree / Family Tree
        ↓
Relationship Detection
        ↓
Relationship-Specific Kinship Coefficients
        ↓
DNA Genotypes
      ↙   ↘
    CE     MPS
     ↓      ↓
Allele Frequencies
     ↓      ↓
Per-Locus Likelihood Ratios
      ↘   ↙
   CE vs MPS Comparison
        ↓
Overall Kinship LR
```

---

## ✨ Features

- Object-oriented pedigree representation
- Family relationship detection using graph traversal
- Breadth-First Search (BFS) for navigating family structures
- Detection of relationships including:
  - Parent-child
  - Full siblings
  - Grandparent-grandchild
  - Uncle/aunt relationships
  - First cousins
  - First cousins once/twice removed
  - Second cousins
  - Other extended pedigree relationships
- STR genotype processing
- Relationship-specific kinship coefficient lookup
- Population allele-frequency integration
- Per-locus kinship likelihood-ratio calculations
- CE and MPS likelihood-ratio comparison
- Overall multi-locus likelihood-ratio calculation
- Handling of previously unseen alleles
- Automated unit testing with `pytest`

---

## 🧬 CE vs MPS

### Capillary Electrophoresis (CE)

CE is a traditional forensic DNA profiling technique that primarily distinguishes STR alleles according to their fragment length.

For example:

```text
Allele: 11
```

Two alleles with the same length may appear identical under CE even when their underlying DNA sequences are different.

### Massively Parallel Sequencing (MPS)

MPS provides sequence-level information and can distinguish variants that may have the same apparent STR length.

For example:

```text
CE:
11

MPS:
11a
11b
11c
```

This additional sequence information can affect allele frequencies and therefore influence the statistical strength of kinship evidence.

The project investigates these differences by comparing:

```text
LR(MPS) vs LR(CE)
```

for the same pair of individuals and relationship.

---

## 🧠 Relationship Detection

Family structures are represented as graphs.

Each individual is connected through relationships such as:

```text
Parent
Child
Partner
Sibling
Ancestor
Descendant
```

Breadth-First Search is used to traverse pedigrees while avoiding repeated visits to the same individual.

The program determines shared ancestors and generational distances to classify relationships.

For cousin relationships:

```text
cousin degree = min(distance_A, distance_B) - 1
```

and:

```text
removed = |distance_A - distance_B|
```

For example:

```text
distance_A = 2
distance_B = 3
```

corresponds to:

```text
First cousins once removed
```

---

## 📊 Kinship Likelihood Ratios

After determining the relationship between two individuals, the program evaluates their STR DNA profiles.

The likelihood ratio is conceptually:

```text
     P(DNA evidence | related)
LR = --------------------------
     P(DNA evidence | unrelated)
```

Interpretation:

- **LR > 1** → DNA evidence supports the proposed relationship
- **LR ≈ 1** → evidence does not strongly favor either hypothesis
- **LR < 1** → evidence favors the unrelated hypothesis

Likelihood ratios are calculated separately for each STR locus.

The overall LR is obtained by combining the evidence across multiple loci.

```text
Overall LR = LR₁ × LR₂ × LR₃ × ... × LRₙ
```

The analysis is performed independently for both CE and MPS data.

---

## 🧪 STR Loci

The analysis supports commonly used forensic STR markers including:

```text
CSF1PO
D10S1248
D12S391
D13S317
D16S539
D18S51
D19S433
D1S1656
D21S11
D22S1045
D2S1338
D2S441
D3S1358
D5S818
D7S820
D8S1179
FGA
TH01
TPOX
vWA
```

---

## 📁 Project Structure

```text
forensic-kinship-ce-vs-mps/
│
├── README.md
├── analyze_family_tree.py
├── kinship-coefficients.csv
│
├── family1_config.py
├── family2_config.py
├── family3_config.py
├── family45_config.py
│
├── kinship/
│   ├── __init__.py
│   ├── family_tree.py
│   └── kinship_calculations.py
│
└── tests/
    ├── test_extract_relationship.py
    ├── test_family2_relationships.py
    ├── test_family3_relationships.py
    ├── test_family45_relationships.py
    └── test_traverse_all_families.py
```

---

## 🛠️ Technologies Used

- Python
- Pandas
- NumPy
- Pytest
- Object-Oriented Programming
- Graph Traversal / Breadth-First Search
- Statistical Likelihood Ratios
- Forensic STR Analysis

---

## 🚀 Running the Project

Clone the repository:

```bash
git clone https://github.com/AishaAsif1/forensic-kinship-ce-vs-mps.git
```

Enter the project directory:

```bash
cd forensic-kinship-ce-vs-mps
```

Install the required Python libraries:

```bash
pip install pandas numpy openpyxl pytest
```

Run the tests:

```bash
pytest
```

---

## ✅ Testing

The project includes automated tests for pedigree traversal and relationship identification.

Current test suite:

```text
16 tests passed
```

Tests cover scenarios such as:

- Full siblings
- Parent-child relationships
- Grandparent relationships
- Cousin relationships
- Cousins once removed
- Invalid identifiers
- Self-comparisons
- Duplicate traversal prevention

---

## 📂 Dataset Notice

The original project was developed using CE and MPS STR genotype datasets together with population allele-frequency reference data.

The raw genotype and spreadsheet datasets are **not included in this public repository** because redistribution rights and data-use restrictions may differ between data sources.

Users should provide appropriately licensed genotype and allele-frequency datasets when reproducing the full analysis.

---

## 🎯 Project Goal

The primary objective of this project is to explore whether the additional sequence-level information provided by MPS changes or improves the statistical evaluation of biological relationships compared with conventional CE-based STR profiling.

In simplified terms:

```text
CE
↓
STR length information

MPS
↓
STR sequence-level information

More genetic resolution
↓
Potentially different allele frequencies
↓
Potentially different kinship likelihood ratios
```

---

## ⚠️ Disclaimer

This project was developed for educational and research purposes.

It is not intended to replace validated forensic software, accredited laboratory procedures, or professional forensic interpretation in legal or clinical settings.

---

## 👩‍💻 Author

**Aisha Asif**

Computer / Software Engineering  
Interested in Artificial Intelligence, Data Analysis, Software Engineering, and Applied Research