"""Run the 1991 SIPP example with the Causal Semantics expert environment.

    python retirement_401k.py [--data pension.rda] [--output results.json]

Eight reference rows reduce to six distinct specifications. These are illustrative
linear estimates on the supplied formulas, not reproductions of the cited estimators.
Source: https://rdrr.io/cran/hdm/man/pension.html
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import urllib.request

import numpy as np
import pyreadr

HERE = Path(__file__).resolve().parent
if (HERE.parent / "causal_semantics" / "__init__.py").is_file():
    sys.path.insert(0, str(HERE.parent))

import causal_semantics
from causal_semantics.dependence import assess, check_pair

URL = ("https://raw.githubusercontent.com/MartinSpindler/hdm/"
       "51557106c20501459b3520810a2897eaccc4c33c/data/pension.rda")
SHA256 = "5c279644a2cc19af43ad6e15d6f70eb7ec4868103855dc6dfbba5766a6e49970"
BASE = "inc age fsize educ db marr twoearn"
IV = (BASE + " ira hown").split()
OLS = (BASE + " pira hown").split()
SPECS = [
    ("Belloni et al. (2017) / Kaido & Wüthrich (2020)", "net_tfa", "p401", IV),
    ("Ura (2021)", "net_tfa", "p401", [*IV, "age_squared"]),
    ("Chen & Hsiang (2019)", "net_nifa", "p401", IV),
    ("Chen, Huang & Tien (2021)", "tw", "p401", IV),
    ("Ahrens et al. (2023) / Fingerhut et al. (2022)", "net_tfa", "e401", OLS),
    ("Aouar, Pham & Rotaru (2024)", "tfa", "e401", OLS),
]


def load(path=None):
    if path is None:
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / "pension.rda"
            with urllib.request.urlopen(URL, timeout=60) as response:
                file.write_bytes(response.read())
            return load(file)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Expected the pinned hdm pension.rda file")
    frame = pyreadr.read_r(str(path))["pension"]
    if len(frame) != 9915 or frame.isna().any().any():
        raise ValueError("Unexpected SIPP sample")
    frame["age_squared"] = frame.age.astype(float)**2
    return frame


def estimate(df, name, outcome, exposure, controls):
    """Partial out the controls, then use eligibility as the instrument or exposure."""
    design = np.column_stack((np.ones(len(df)), df[controls]))
    target = df[["e401", exposure, outcome]].to_numpy(float)
    coef, _, rank, _ = np.linalg.lstsq(design, target, rcond=None)
    z, d, y = (target - design @ coef).T
    if rank != design.shape[1] or abs(z @ d) < 1e-9:
        raise ValueError("Singular model or unidentified coefficient")
    beta = (z @ y) / (z @ d)
    # HC1 sandwich for one residualized regressor and one instrument.
    n = len(df)
    se = np.linalg.norm(z * (y - beta * d)) / abs(z @ d) * np.sqrt(n / (n - rank - 1))
    rhs = " + ".join("I(age^2)" if c == "age_squared" else c for c in controls)
    formulas = [f"{outcome} ~ {exposure} + {rhs}"]
    if exposure == "p401":
        formulas.append(f"p401 ~ e401 + {rhs}")
    return dict(reference=name, formulas=formulas, outcome=outcome, exposure=exposure,
                estimator="2SLS" if exposure == "p401" else "OLS",
                first_stage=float(z @ d / (z @ z)) if exposure == "p401" else None,
                coefficient_usd=float(beta), hc1_se=float(se),
                interval_95=[float(beta - 1.96 * se), float(beta + 1.96 * se)])


def analyze(frame):
    from causal_semantics.pipeline import CausalSemantics
    home = Path(causal_semantics.__file__).resolve().parent.parent
    previous = Path.cwd()
    try:
        os.chdir(home)
        expert = CausalSemantics.load("checkpoints/jepa_all.pt")
        question = "In the 1991 SIPP survey, does 401(k) eligibility affect net financial assets?"
        theory = expert.theory_map(question, "eligibility for a 401(k) plan", "net financial assets")
    finally:
        os.chdir(previous)
    raw_gap = frame.groupby("e401").net_tfa.mean().diff().loc[1]
    pair = check_pair(frame, "e401", "net_tfa", OLS, seed=1991)
    estimates = [estimate(frame, *spec) for spec in SPECS]
    return dict(source=URL, sha256=SHA256, n=len(frame), eligible=int(frame.e401.sum()),
                enrolled=int(frame.p401.sum()), raw_gap_usd=float(raw_gap),
                specifications=estimates, dependence=pair, semantic_prior=theory["pi"],
                evidence_check=assess(pair, theory["pi"]),
                limits=["No randomized assignment is established by these data.",
                        "The rank diagnostic allows curved controls. Dollar coefficients use the stated linear formulas.",
                        "The IV interpretation requires conditional exogeneity, exclusion and a relevant first stage.",
                        "All fits are unweighted. The HC1 intervals assume independent rows."])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = analyze(load(args.data))
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(f"1991 SIPP   {result['n']:,} households   {result['eligible']:,} eligible   {result['enrolled']:,} enrolled")
    raw = result["dependence"]["raw"]
    print(f"Eligibility and net financial assets   Spearman {raw['spearman_rho']:.3f}   Kendall {raw['kendall_tau_b']:.3f}")
    print(f"Raw mean gap   ${result['raw_gap_usd']:,.0f}")
    for row in result["specifications"]:
        print(f"{row['estimator']:4s}  {row['exposure']:4s}  {row['outcome']:8s}  ${row['coefficient_usd']:,.0f}  {row['reference']}")
    print(f"Semantic prior {result['semantic_prior']:.3f}   {result['evidence_check']['status']}")
    print("Differences in savings alone cannot establish what eligibility caused.")


if __name__ == "__main__":
    main()
