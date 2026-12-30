# Open Finance Advice Model

Reproducibility software accompanying Daniele Allega and Gabriele Rizzo, *Whose Financial Agility? Personalised Advice and Conflicts of Interest under Open Finance*, Journal of Financial and Monetary Economics 14(1), 2026, pp. 126–147, [article catalogue](https://ali-society.github.io/publications/open-finance.html), printed DOI `10.65672/jfme.2026.1.9`.

## Contents

- `code/advice_model.py`: stylised customer-choice model and replication aggregator.
- `code/figures.py`: generates Figures 2–4 and the numerical results, including the robustness table and welfare quantities.
- `code/fig1.py`: generates Figure 1 (conceptual framework).
- `code/audit_numbers.py`: recomputes quantities quoted in the article and Table 3.
- `code/bound_check.py`: numerical checks of Propositions 1, 3 and 4 (not a mathematical proof).
- `results.json`, `number_audit.md`, `bound_check_output.txt`: original archived scientific outputs.
- `code/verify_reproduction.py`: independent verifier of archived outputs and corrected maximum replication standard errors; it does not overwrite the historical outputs.
- `SHA256SUMS.txt`: checksums of the nine original inputs and outputs, preserved without changes.
- [`regenerated-figures/`](regenerated-figures/): four supplementary 300 DPI plots newly rendered directly from the archived code; separate checksum manifest and rendering instructions. These do not replace the publisher figures.

## Reproduction

Use a disposable copy because these programs write output files. From the repository root:

```bash
python -m pip install -r requirements.txt
mkdir -p figures
python code/figures.py
python code/fig1.py
python code/audit_numbers.py
python code/bound_check.py > bound_check_output.txt
python code/verify_reproduction.py
```

The original simulation uses NumPy's `default_rng`, seeds 0 through 19, and 50,000 synthetic customers per scenario. The numerical results were independently re-executed on Python 3.12.16 and NumPy 2.3.5: 91 distinct scenarios and 197 archived scalar outputs matched exactly (maximum absolute difference zero); the archived proposition-check quantities also matched. The originally reported environment used NumPy 2.2.6. Figure rendering can depend on Matplotlib and fonts.

## Interpretation and version fidelity

The archived numerical model and means are preserved. The historical standard-error calculation uses `numpy.std` with its default `ddof=0`, divided by the square root of the number of replications. A sample-standard-error convention uses `ddof=1`. For the Figure 4 firewall scenario, the originally recorded in-house share is 80.837%; its historical replication standard error is 3.02786 percentage points, not 1.8. With sample standard deviation the corresponding standard error is 3.10652 percentage points. Across the reported loss and share quantities (134 loss values and 23 share values across 87 distinct scenarios), the largest historical replication errors were 0.03364156 and 3.02785863 percentage points; the corresponding sample standard errors are 0.03451551 and 3.10651741. The corrected manuscript therefore reports approximately 0.035 and 3.11 percentage points. These reporting corrections do not change the simulated means. The suitability fallback is a mathematical simulation convention, not a lawful exception to suitability rules. Zero customer-value weight and equal margins require a customer-best tie-breaking rule for zero conflict loss; the archived `argmax` has an order-dependent tie-break.

All rights reserved. See `LICENSE`.
