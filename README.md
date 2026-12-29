# The Sharp Price of Nested Rational Approximation

Exact moment tests for optimal nested denominator selection and reverse greedy deletion.

**Gabriel Magalhães Nunes Guimarães** · [ORCID](https://orcid.org/0000-0001-6289-2233) · Version 1.0.0 · 2026-12-29 · [CC BY 4.0](LICENSE)

[Read the preprint](nested-rational-approximation.pdf) · [LaTeX source](paper/main.tex) · [Reference tables](data/) · [Tests](tests/)

[Zenodo record](https://zenodo.org/records/25764914) · Version DOI (v1.0.0): [10.5281/zenodo.25764914](https://doi.org/10.5281/zenodo.25764914) · Concept DOI (all versions): [10.5281/zenodo.25764913](https://doi.org/10.5281/zenodo.25764913)

We compare the best ordering of n coalescing quadratic denominator factors with the optimum subset at each size. For positive fixed residues and distinct fixed offsets, the worst relative error has an integer power law. Its largest exponent over residues on every prescribed pool is floor((n-1)/3). Reverse greedy deletion can lose floor((n-1)/2) powers even when a bounded-loss ordering exists. The optimal exponent equals a degree deficit for interpolatory quadrature with unrestricted induced weights. A uniform comparison by finitely many moments handles near-cancellation, and a four-site example relates the loss to rational height.

## Quick start

Use Python 3.12 with assertions enabled. Run from this directory. The full build needs pdfLaTeX, Latin Modern and standard LaTeX packages such as titlesec, caption and needspace. On a Debian-based system the package set used in the CI configuration includes texlive-latex-extra, texlive-fonts-recommended, lmodern and poppler-utils.

    python -m venv .venv
    . .venv/bin/activate
    python -m pip install -r requirements.txt
    python -B reproduce.py all

On Windows activate with `.venv\Scripts\activate`. The Python commands are the same.

| Command | Output |
| --- | --- |
| `python -B reproduce.py test` | Unit tests only |
| `python -B reproduce.py check` | Tests, new tables, comparison with the references and regenerated vector plots |
| `python -B reproduce.py paper` | Two pdfLaTeX passes using the distributed figures, without running the experiments |
| `python -B reproduce.py all` | All tests and a fresh build with regenerated figures |

The rebuilt manuscript is in `build/nested-rational-approximation.pdf`. The checks use `build/data/`, leaving the original data untouched. The numeric comparison accepts small differences in selected floating columns with relative tolerance 5e-9 and absolute tolerance 5e-9, except singular values where the absolute tolerance is zero. Integer and categorical fields require exact equality. The experiment scripts also apply problem-specific checks. Differences in fonts and PDF metadata can change the binary PDF.

## Reproduce and extend

The full scripts are in `experiments/`. The exact checks need only the Python standard library. The plots use NumPy and Matplotlib. The following command works independently of the plots.

    python -B experiments/ordering.py example.json

The input arrays `sites` and `weights` accept JSON integers and quoted rational numbers. Indices in the answer start at 1. The supplied example returns exponent 1 and the list [2, 1, 3, 4]. Ties are resolved deterministically. The solver minimizes the asymptotic exponent. It does not optimize the leading constant or the error at a specified separation. Its subset dynamic program is exponential in the number of factors.

## Tables and tests

- `poles_checks.csv` records 13 examples, including the special four-site pool. The orbit is r_i=(i-1)/i for i=1,...,n. The max_orders entries are indexed by increasing proper budget. Integer weights are listed in site order. Across these instances 16,370 proper nonempty subsets are checked. Permutations are checked through n=7.
- `greedy_checks.csv` uses a second set of weights, testing 16,354 subsets. The U column and first deletion are one-based. A unique first deletion and the order of every subset suffice for the greedy exponent, whatever later ties occur.
- `tests/test_core.py` independently integrates Lagrange polynomials on the four-site pool, checks the solver witness, rejects invalid inputs and checks bounded-loss examples.
- The solver and both checkers use integer or rational arithmetic. The continuous uniform-error estimates are proved in the paper.

## Source and citation

Build the paper manually by entering `paper/` and running `pdflatex main.tex` twice. The bibliography is embedded via `references.tex`. The file `references.bib` is provided for reuse. The source is independent of the other preprints. The original run used Python 3.12.16. See `data/reference.log` and the direct dependency pins.

`CITATION.cff` describes the software and the preferred paper citation. CITATION.bib also provides the paper citation, and .zenodo.json contains the archival metadata. The manuscript discloses AI assistance.

## License

The manuscript, source code and data in this repository are licensed under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/) (CC-BY-4.0). See [LICENSE](LICENSE) for the full text.
