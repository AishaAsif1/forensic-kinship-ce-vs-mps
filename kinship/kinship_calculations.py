# kinship/kinship_calculations.py

from __future__ import annotations

from typing import List, Tuple, Dict
from fractions import Fraction
import importlib

import pandas as pd

from analyze_family_tree import extract_relationship


# ============================================================================
# Public API – will be called from the Phase-2 notebook
# ============================================================================

def compute_kinship_lr(
    A: str,
    B: str,
    family_config_name,
    kinship_coefficients_filepath: str,
    ce_af_filepath: str,
    mps_af_filepath: str,
    ce_genotype_filepath: str,
    mps_genotype_filepath: str,
    loci_to_test: List[str],
) -> Tuple[pd.DataFrame, str]:
    """
       Main Phase-2 API.

       High-level steps:
         1. Use the Phase-1 function extract_relationship() on the chosen
            family configuration to determine the relationship type
            between A and B (e.g. 'first_cousins').
         2. Look up the corresponding kinship coefficients (k0, k1, k2)
            from kinship-coefficients.csv.
         3. Load CE and MPS allele-frequency tables and genotype tables.
         4. For each requested locus:
              - adjust the allele frequencies for any "unseen" alleles
                using the 5 / (N + 5) rule, where N is the sample size;
              - compute a locus LR using the Table 2 genotype-pattern
                formulas and k0,k1,k2;
              - do this separately for CE and MPS to obtain LR(CE),
                LR(MPS), and their ratio.
         5. Return a DataFrame with per-locus LR values together with the
            relationship type string from Phase 1.
       """

    # ------------------------------------------------------------------
    # 1. Load family config module and determine relationship type (Phase 1)
    # ------------------------------------------------------------------
    if isinstance(family_config_name, str):
        family_config_module = importlib.import_module(family_config_name)
    else:
        # Already a module object
        family_config_module = family_config_name

    relationship_type = extract_relationship(A, B, family_config_module)

    # ------------------------------------------------------------------
    # 2. Load kinship coefficients and get (k0, k1, k2) for this relation
    # ------------------------------------------------------------------
    kinship_coeffs = load_kinship_coefficients(kinship_coefficients_filepath)

    if relationship_type not in kinship_coeffs:
        # Fallback (very defensive); you can also choose to raise instead.
        # But 'unrelated' should always exist in the CSV.
        if "unrelated" in kinship_coeffs:
            k0, k1, k2 = kinship_coeffs["unrelated"]
        else:
            raise KeyError(
                f"Relationship '{relationship_type}' not found in kinship coefficients."
            )
    else:
        k0, k1, k2 = kinship_coeffs[relationship_type]

    # ------------------------------------------------------------------
    # 3. Load allele frequencies and genotypes (CE + MPS)
    # ------------------------------------------------------------------
    af_ce = _load_allele_frequencies_ce(ce_af_filepath)
    af_mps = _load_allele_frequencies_mps(mps_af_filepath)

    gen_ce = _load_genotypes_ce(ce_genotype_filepath)
    gen_mps = _load_genotypes_mps(mps_genotype_filepath)

    N_ce = len(gen_ce)
    N_mps = len(gen_mps)

    # Sanity: ensure A and B exist in genotype tables
    if A not in gen_ce or B not in gen_ce:
        raise KeyError(f"Sample(s) {A} or {B} not found in CE genotypes.")
    if A not in gen_mps or B not in gen_mps:
        raise KeyError(f"Sample(s) {A} or {B} not found in MPS genotypes.")

    # ------------------------------------------------------------------
    # 4. For each locus: adjust AFs, compute LR (CE + MPS), build rows
    # ------------------------------------------------------------------
    rows = []

    for locus in loci_to_test:
        # ---------------- CE part ----------------
        ce_gen_A = gen_ce[A].get(locus)
        ce_gen_B = gen_ce[B].get(locus)

        ce_lr = None
        ce_gen_A_str = ""
        ce_gen_B_str = ""

        if ce_gen_A is not None and ce_gen_B is not None:
            ce_gen_A_str = "/".join(ce_gen_A)
            ce_gen_B_str = "/".join(ce_gen_B)

            # Adjust AFs for A+B alleles at this locus (CE)
            observed_ce = list(ce_gen_A) + list(ce_gen_B)
            ce_af_locus_orig = af_ce[locus]
            ce_af_adj = _adjust_af_for_unseen_alleles(
                ce_af_locus_orig,
                observed_ce,
                N_samples=N_ce,
            )

            ce_lr = _compute_locus_lr(
                ce_gen_A,
                ce_gen_B,
                ce_af_adj,
                k0,
                k1,
                k2,
            )

        # ---------------- MPS part ----------------
        mps_gen_A = gen_mps[A].get(locus)
        mps_gen_B = gen_mps[B].get(locus)

        mps_lr = None
        mps_gen_A_str = ""
        mps_gen_B_str = ""

        if mps_gen_A is not None and mps_gen_B is not None:
            mps_gen_A_str = "/".join(mps_gen_A)
            mps_gen_B_str = "/".join(mps_gen_B)

            # Adjust AFs for A+B alleles at this locus (MPS)
            observed_mps = list(mps_gen_A) + list(mps_gen_B)
            mps_af_locus_orig = af_mps[locus]
            mps_af_adj = _adjust_af_for_unseen_alleles(
                mps_af_locus_orig,
                observed_mps,
                N_samples=N_mps,
            )

            mps_lr = _compute_locus_lr(
                mps_gen_A,
                mps_gen_B,
                mps_af_adj,
                k0,
                k1,
                k2,
            )

        # Compute LR ratio if both LRs are available and CE LR not zero
        ratio = None
        if mps_lr is not None and ce_lr not in (None, 0):
            ratio = mps_lr / ce_lr

        rows.append(
            {
                "Locus": locus,
                "CE genotype A": ce_gen_A_str,
                "CE genotype B": ce_gen_B_str,
                "MPS genotype A": mps_gen_A_str,
                "MPS genotype B": mps_gen_B_str,
                "LR (MPS)": mps_lr,
                "LR (CE)": ce_lr,
                "LR(MPS)/LR(CE)": ratio,
            }
        )

    lr_df = pd.DataFrame(
        rows,
        columns=[
            "Locus",
            "CE genotype A",
            "CE genotype B",
            "MPS genotype A",
            "MPS genotype B",
            "LR (MPS)",
            "LR (CE)",
            "LR(MPS)/LR(CE)",
        ],
    )

    return lr_df, relationship_type
def compute_overall_lr(lr_df: pd.DataFrame) -> Tuple[float, float]:
    """Return product LR for CE and MPS across all loci."""
    ce_prod = float(lr_df["LR (CE)"].prod())
    mps_prod = float(lr_df["LR (MPS)"].prod())
    return ce_prod, mps_prod

# ============================================================================
# Helper 1: Load and parse kinship coefficients
# ============================================================================

def _safe_eval_denominator(expr: str) -> int:
    """
    Evaluate simple integer expressions like '2 * 2 * 2' safely.

    Supports:
        - plain integers: '4'
        - products: '2 * 2', '3 * 4 * 2'

    This is ONLY for the very simple expressions used in the CSV file.
    """
    expr = expr.strip()
    if "*" not in expr:
        return int(expr)

    result = 1
    for part in expr.split("*"):
        part = part.strip()
        if not part:
            continue
        result *= int(part)
    return result


def _parse_fraction_expr(raw) -> float:
    """
    Parse a kinship coefficient cell from the CSV into a float.

    After converting to string and stripping, the values can look like:
        '', 'nan', 'NaN'      -> 0.0
        '0'                   -> 0.0
        '1'                   -> 1.0
        'Fraction( 1, 4 )'
        'Fraction( 1, 2 * 2 )'

    Returns
    -------
    float
        Numeric value of the coefficient.
    """
    s = str(raw).strip()

    # Treat empty / 'nan' / 'NaN' as zero
    if s == "" or s.lower() == "nan":
        return 0.0
    if s == "0":
        return 0.0
    if s == "1":
        return 1.0

    # Everything else should be a Fraction(...) expression
    if not s.startswith("Fraction"):
        raise ValueError(f"Unexpected coefficient format: {s}")

    # Extract the "numerator, denominator" part
    inside = s[s.find("(") + 1 : s.rfind(")")]
    num_str, denom_str = inside.split(",", 1)

    numerator = int(num_str.strip())
    denom_expr = denom_str.strip()
    denominator = _safe_eval_denominator(denom_expr)

    frac = Fraction(numerator, denominator)
    return float(frac)


def load_kinship_coefficients(path: str) -> Dict[str, Tuple[float, float, float]]:
    """
    Load kinship coefficients from the CSV file (pipe-separated).

    The file has columns something like:
        relationship | k_0 | k_1 | k_2

    But with lots of spaces and possibly a BOM on the first column.
    We normalise column names and parse Fraction(...) strings.

    Parameters
    ----------
    path : str
        Path to kinship-coefficients.csv

    Returns
    -------
    dict[str, tuple[float, float, float]]
        Mapping: relationship name -> (k0, k1, k2)
    """
    # Read all columns as strings so pandas does not convert to floats/NaN.
    df = pd.read_csv(path, sep="|", dtype=str)

    # Normalise column names: lower-case, stripped, BOM removed.
    cleaned_cols = []
    for c in df.columns:
        c_clean = str(c).strip().lower()
        c_clean = c_clean.replace("\ufeff", "")  # remove possible BOM
        cleaned_cols.append(c_clean)
    df.columns = cleaned_cols

    # Helper to find the real column name even if there is extra junk.
    def find_col(prefix: str) -> str:
        for col in df.columns:
            if col.startswith(prefix):
                return col
        raise KeyError(
            f"Expected a column starting with '{prefix}' in {list(df.columns)!r}"
        )

    rel_col = find_col("relationship")
    k0_col = find_col("k_0")
    k1_col = find_col("k_1")
    k2_col = find_col("k_2")

    coeffs: Dict[str, Tuple[float, float, float]] = {}

    for _, row in df.iterrows():
        rel = str(row[rel_col]).strip()
        k0 = _parse_fraction_expr(row[k0_col])
        k1 = _parse_fraction_expr(row[k1_col])
        k2 = _parse_fraction_expr(row[k2_col])
        coeffs[rel] = (k0, k1, k2)

    return coeffs


# ============================================================================
# (Future helpers will go below: allele frequencies, genotypes, LR formulas)
# ============================================================================

# Example stubs so PyCharm doesn't complain when we add them later.
# We'll implement these properly step by step.

# ============================================================================
# Helper 2: Load allele-frequency tables (CE + MPS)
# ============================================================================

def _load_allele_frequencies_generic(path: str) -> Dict[str, Dict[str, float]]:
    """
    Load an allele-frequency Excel file into a nested dict.

    The NIST CE/MPS AF files have the form:
        allele | CSF1PO | D10S1248 | D12S391 | ...

    Each row corresponds to a single allele. Each locus column either has:
        - a numeric frequency, or
        - NaN (allele not used at that locus).

    Returns
    -------
    dict[str, dict[str, float]]
        Outer dict: locus name -> (inner dict: allele -> frequency)

    NOTE: We normalise allele labels so that numeric alleles like 8.0 become '8',
          which matches the genotype files.
    """
    df = pd.read_excel(path)

    # Normalise column names: just strip spaces
    original_cols = list(df.columns)
    norm_cols = [str(c).strip() for c in original_cols]
    df.columns = norm_cols

    # Find the allele column (e.g. 'allele' or 'Allele')
    allele_col = None
    for c in df.columns:
        if c.lower().startswith("allele"):
            allele_col = c
            break
    if allele_col is None:
        raise KeyError(f"Could not find an 'allele' column in {df.columns!r}")

    locus_cols = [c for c in df.columns if c != allele_col]

    # Outer: locus -> {allele: freq}
    af: Dict[str, Dict[str, float]] = {loc: {} for loc in locus_cols}

    for _, row in df.iterrows():
        allele_raw = row[allele_col]
        if pd.isna(allele_raw):
            continue

        # Normalise allele label:
        # - if numeric and integer like 8.0 -> '8'
        # - otherwise use the string as-is
        try:
            num_val = float(allele_raw)
            if num_val.is_integer():
                allele = str(int(num_val))
            else:
                allele = str(num_val)
        except (ValueError, TypeError):
            allele = str(allele_raw).strip()

        for locus in locus_cols:
            val = row[locus]
            if pd.isna(val):
                continue
            freq = float(val)
            af[locus][allele] = freq

    return af

def _load_allele_frequencies_ce(path: str) -> Dict[str, Dict[str, float]]:
    """
    Load CE allele frequencies (NIST CE AF file).

    Returns:
        dict[locus][allele] = frequency
    """
    return _load_allele_frequencies_generic(path)


def _load_allele_frequencies_mps(path: str) -> Dict[str, Dict[str, float]]:
    """
    Load MPS allele frequencies (NIST MPS AF file).

    Returns:
        dict[locus][allele] = frequency
    """
    return _load_allele_frequencies_generic(path)

# ============================================================================
# Helper 2b: Adjust allele frequencies for unseen alleles (per case)
# ============================================================================
    # Implements the example-allele-frequency-adjustment.ods logic:
    # - each new allele gets default frequency 5 / (N + 5)
    # - existing allele frequencies are scaled so the total still sums to 1.0

def _adjust_af_for_unseen_alleles(
    locus_af: Dict[str, float],
    observed_alleles: List[str],
    N_samples: int,
) -> Dict[str, float]:
    """
    Given the original allele frequencies for one locus and the alleles
    observed in A and B's genotypes, adjust the frequencies to account for
    unseen alleles using the "5 / (N + 5)" rule.

    Parameters
    ----------
    locus_af : dict[str, float]
        Original allele -> frequency mapping for this locus (from NIST tables).
    observed_alleles : list[str]
        Alleles seen in the case (e.g. from A and B's genotypes) at this locus.
    N_samples : int
        Number of profiles in the genotype dataset (e.g. 49).

    Returns
    -------
    dict[str, float]
        New allele -> frequency mapping that:
          - Includes any previously unseen alleles with default freq.
          - Has all frequencies (existing + new) summing to 1.0.
    """
    # Work on a copy so we never mutate the original AF table.
    new_af = dict(locus_af)

    # Determine which observed alleles are not in the AF table.
    unseen = [a for a in observed_alleles if a not in new_af]

    if not unseen:
        # Nothing to adjust; return a fresh copy of the original.
        return new_af

    # Default frequency for each unseen allele
    default_freq = 5.0 / (N_samples + 5.0)
    k = len(unseen)
    total_new_mass = k * default_freq

    # Sum of original frequencies
    sum_old = sum(new_af.values())
    if sum_old <= 0.0:
        # Extremely unlikely; if it happens, just spread the remaining mass evenly.
        equal_freq = (1.0 - total_new_mass) / max(len(new_af), 1)
        for allele in new_af:
            new_af[allele] = equal_freq
    else:
        # Scale existing alleles so that their total is 1 - total_new_mass
        target_existing = 1.0 - total_new_mass
        scale = target_existing / sum_old
        for allele in list(new_af.keys()):
            new_af[allele] = new_af[allele] * scale

    # Now add each unseen allele with default_freq
    for allele in unseen:
        new_af[allele] = default_freq

    # Tiny renormalization for rounding
    total = sum(new_af.values())
    if total > 0:
        for allele in list(new_af.keys()):
            new_af[allele] = new_af[allele] / total

    return new_af

# ============================================================================
# Helper 3: Load genotype tables (CE + MPS)
# ============================================================================

def _load_genotypes_generic(path: str) -> Dict[str, Dict[str, Tuple[str, str]]]:
    """
    Load a genotype Excel file into a nested dict.

    Expected format (both CE and MPS files):
        'Sample id' | CSF1PO 1 | CSF1PO 2 | D10S1248 1 | D10S1248 2 | ...

    Returns
    -------
    dict[str, dict[str, tuple[str, str]]]
        Outer: sample_id
        Inner: locus -> (allele1, allele2) as strings
    """
    df = pd.read_excel(path)

    # Normalise column names: just strip spaces
    cols = [str(c).strip() for c in df.columns]
    df.columns = cols

    # Find the 'Sample id' column (case-insensitive)
    sample_col = None
    for c in df.columns:
        if c.lower().startswith("sample id"):
            sample_col = c
            break
    if sample_col is None:
        raise KeyError(f"Could not find a 'Sample id' column in {df.columns!r}")

    locus_cols = [c for c in df.columns if c != sample_col]

    # Outer dict: sample_id -> (inner dict: locus -> (allele1, allele2))
    genotypes: Dict[str, Dict[str, Tuple[str, str]]] = {}

    for _, row in df.iterrows():
        sample_id_raw = row[sample_col]
        if pd.isna(sample_id_raw):
            continue
        sample_id = str(sample_id_raw).strip()

        # inner structure: locus -> [allele1, allele2]
        per_locus: Dict[str, List[str | None]] = {}

        for col in locus_cols:
            value = row[col]
            if pd.isna(value):
                # Missing allele at this position; skip
                continue

            value_str = str(value).strip()
            if value_str == "":
                continue

            # Column name like 'CSF1PO 1' or 'D10S1248 2'
            parts = col.split()
            if len(parts) < 2:
                # Unexpected column name, ignore
                continue
            locus = parts[0].strip()
            which = parts[1].strip()  # '1' or '2'

            # Ensure we have a [None, None] list for this locus
            if locus not in per_locus:
                per_locus[locus] = [None, None]

            if which == "1":
                per_locus[locus][0] = value_str
            elif which == "2":
                per_locus[locus][1] = value_str
            else:
                # Unexpected index, ignore (should not happen)
                continue

        # Convert [allele1, allele2] lists into tuples, skip loci with missing allele
        locus_to_tuple: Dict[str, Tuple[str, str]] = {}
        for locus, alleles in per_locus.items():
            a1, a2 = alleles
            if a1 is None or a2 is None:
                # Incomplete genotype for this locus; we can choose to skip
                continue
            locus_to_tuple[locus] = (a1, a2)

        genotypes[sample_id] = locus_to_tuple

    return genotypes


def _load_genotypes_ce(path: str) -> Dict[str, Dict[str, Tuple[str, str]]]:
    """
    Load CE genotypes for all individuals.

    Returns:
        dict[sample_id][locus] = (allele1, allele2) as strings
    """
    return _load_genotypes_generic(path)


def _load_genotypes_mps(path: str) -> Dict[str, Dict[str, Tuple[str, str]]]:
    """
    Load MPS genotypes for all individuals.

    Returns:
        dict[sample_id][locus] = (allele1, allele2) as strings
    """
    return _load_genotypes_generic(path)
# ============================================================================
# Helper 4: Compute per-locus LR from genotypes + AF + k0,k1,k2
# ============================================================================
    # The cases below follow the genotype-pattern LR formulas from Table 2
    # in the project description. We first classify the pattern
    # (homozygous/heterozygous, shared allele or not) and then plug the
    # allele frequencies into the corresponding formula.

def _compute_locus_lr(
    geno_A: Tuple[str, str],
    geno_B: Tuple[str, str],
    locus_af: Dict[str, float],
    k0: float,
    k1: float,
    k2: float,
) -> float:
    """
    Compute the LR for a single locus using Table 2 genotype patterns.

    geno_A / geno_B: tuples like ('10', '11')
    locus_af: dict[allele] -> freq (already adjusted if needed)
    k0, k1, k2: kinship coefficients for the relationship under test
    """

    # Canonicalize genotypes: sort alleles inside each genotype
    a1, a2 = geno_A
    b1, b2 = geno_B

    g1 = tuple(sorted([a1, a2]))
    g2 = tuple(sorted([b1, b2]))

    a1, a2 = g1
    b1, b2 = g2

    set1 = {a1, a2}
    set2 = {b1, b2}
    shared = set1.intersection(set2)

    is_hom1 = (a1 == a2)
    is_hom2 = (b1 == b2)

    # ------------- Case 1: both homozygous -------------
    if is_hom1 and is_hom2:
        if a1 == b1:
            # Ai Ai vs Ai Ai
            pi = locus_af[a1]
            lr = k0 + (2.0 * k1) / pi + k2 / (pi * pi)
        else:
            # Ai Ai vs Aj Aj (Ai != Aj)
            lr = k0

        return float(lr)

    # ------------- Case 2: one homo, one hetero -------------
    if is_hom1 and not is_hom2:
        # First homo, second hetero
        if a1 in set2:
            # Ai Ai vs Ai Aj
            pi = locus_af[a1]
            lr = k0 + k1 / pi
        else:
            # Ai Ai vs Aj Ak (no shared allele)
            lr = k0
        return float(lr)

    if not is_hom1 and is_hom2:
        # Symmetric: swap roles and reuse logic above
        if b1 in set1:
            # Ai Ai vs Ai Aj  (viewed from B as the homo one)
            pi = locus_af[b1]
            lr = k0 + k1 / pi
        else:
            lr = k0
        return float(lr)

    # ------------- Case 3: both heterozygous -------------
    # Now both are heterozygous (Ai Aj type).

    # Same unordered genotype? Ai Aj vs Ai Aj
    if set1 == set2:
        # Let pi, pj be the two alleles' frequencies (order doesn't matter).
        alleles = sorted(list(set1))
        ai = alleles[0]
        aj = alleles[1]
        pi = locus_af[ai]
        pj = locus_af[aj]
        lr = k0 + (k1 / (2.0 * pj)) + (k1 / (2.0 * pi)) + (k2 / (2.0 * pi * pj))
        return float(lr)

    # Share exactly one allele? Ai Aj vs Ai Ak
    if len(shared) == 1:
        # Shared allele is Ai
        ai = next(iter(shared))
        pi = locus_af[ai]
        lr = k0 + (k1 / (2.0 * pi))
        return float(lr)

    # No shared alleles: Ai Aj vs Ak Al (four different alleles)
    lr = k0
    return float(lr)
