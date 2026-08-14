"""Group QOBLIB instance names into graph families for aggregated reporting.

Pooling all 50 instances into one number would hide exactly the distribution-shift
question this project cares about (see SPEC.md), so every report groups by family
first.
"""

import re

_FAMILY_PATTERNS = [
    (r"^brock", "brock"),
    (r"^C\d", "C (DIMACS random)"),
    (r"^R_\d", "R (random, thesis-generated)"),
    (r"^MANN", "MANN"),
    (r"^frb", "frb (BHOSLIB)"),
    (r"^gen\d", "gen (DIMACS generated)"),
    (r"^hamming", "hamming"),
    (r"^johnson", "johnson"),
    (r"^keller", "keller"),
    (r"^p_hat", "p_hat (geometric)"),
    (r"^sloane", "sloane"),
    (r"^sorrell", "sorrell"),
    (r"^c-fat", "c-fat"),
    (r"^es60fst", "es60fst (Steiner)"),
    (r"^socfb", "socfb (real-world social)"),
    (r"^insecta", "insecta (real-world network)"),
    (r"^(aves|mammalia)", "real-world network (other species)"),
    (r"^(karate|football|farm|chesapeake|ibm32)$", "real-world network (misc)"),
]


def family_of(instance_name):
    for pattern, family in _FAMILY_PATTERNS:
        if re.match(pattern, instance_name):
            return family
    return "unclassified"
