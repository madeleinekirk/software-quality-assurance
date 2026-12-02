# Software Quality Assurance

Python workshop projects from a graduate software quality assurance course, covering fuzzing, combinatorial testing, API testing, and machine-learning-based vulnerability prediction.

**Author:** Madeleine Kirk

| Project | Technique | Tools |
|---|---|---|
| [Fuzzing](#fuzzing) | Generates malformed inputs and detects crashes and hangs | `subprocess` |
| [Pairwise Testing](#pairwise-testing) | Covers every pair of tool options with a fraction of the configurations | `allpairspy`, Bandit |
| [API Testing](#api-testing) | Unit tests for a REST API, including expected failures | Flask, `unittest` |
| [Vulnerability Prediction](#vulnerability-prediction) | Predicts vulnerability severity from audit-report data | scikit-learn, pandas |

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Fuzzing

[`fuzzing/fuzzer.py`](fuzzing/fuzzer.py)

A fuzzer that tests how a file-reading program handles bad input. It creates five malformed test files from a seed file (invalid UTF-8, an empty file, a 13 MB file, NULL bytes, and every possible byte value), runs the target program on each one plus `/dev/zero`, and sorts every run into **Ok**, **Crash**, or **Hang** (no exit within 15 seconds). Inputs that crash the target are copied to `crashes/` for reproduction.

**Results** ([`crashes/report.txt`](fuzzing/crashes/report.txt)): the target handled all five malformed files, but crashed on `/dev/zero`, an endless input stream, and was killed by signal 9 (`SIGKILL`).

> The target program (`FileOpener`) and seed file were provided by the course and are not included.

---

## Pairwise Testing

[`pairwise-testing/w9_pairwise.py`](pairwise-testing/w9_pairwise.py)

Testing every combination of a tool's options quickly becomes impractical. This script models four [Bandit](https://github.com/PyCQA/bandit) security-scanner options as test factors (aggregation, severity level, confidence level, and output format), uses `allpairspy` to build a pairwise (t = 2) covering array, runs Bandit once per test case, and then confirms that every pair of option values was tested.

**Results** ([`results/summary.txt`](pairwise-testing/results/summary.txt)):
- 144 possible configurations reduced to **26 test cases**
- **85 of 85** option pairs covered
- Exit codes recorded for each run (issues found / no issues / error)

> Bandit was run against Facebook Research's [DETR](https://github.com/facebookresearch/detr) repository, which is not included here. To run the script, clone it into `pairwise-testing/detr-main`.

---

## API Testing

[`api-testing/simpleApp.py`](api-testing/simpleApp.py) · [`api-testing/testSimpleApp.py`](api-testing/testSimpleApp.py)

A small Flask REST API with GET and POST endpoints, tested with Flask's test client and `unittest`, without starting a server. The suite checks both behavior that should succeed and behavior that should fail:
- **Should succeed:** each endpoint returns `200` with the expected content, and an extra query string is ignored
- **Should be rejected:** a `POST` to a GET-only route returns `405`; uppercase, misspelled, and trailing-slash paths return `404`

```bash
cd api-testing
python3 testSimpleApp.py
```

![All 9 tests passing](api-testing/test-run.png)

---

## Vulnerability Prediction

[`vulnerability-prediction/predictive_testing.py`](vulnerability-prediction/predictive_testing.py)

A vulnerability prediction model for Solidity (Ethereum smart contract) audit findings from the [FORGE-Curated](https://github.com/shenyimings/FORGE-Curated) dataset. The pipeline:
1. Extracts all **2,469** vulnerability findings from the JSON audit reports
2. Counts the CWE categories and affected files for each finding, and records its severity
3. Writes them to [`solidity.csv`](vulnerability-prediction/solidity.csv)
4. Trains a **decision tree** (entropy) and a **support vector machine** to predict severity from CWE count and file count
5. Evaluates both with 10 × 10 cross-validation (10 folds repeated 10 times) using weighted precision, recall, and F-measure

**Results** ([`accuracy.txt`](vulnerability-prediction/accuracy.txt)):

| Model | Precision | Recall | F-measure |
|---|---|---|---|
| Decision Tree | 0.254 | 0.360 | 0.274 |
| SVM | 0.250 | 0.372 | 0.265 |

Neither model beats simply predicting the most common severity (Informational, 37% of findings), and that is the finding: CWE count and file count alone say little about how severe a vulnerability is. A useful model would need features from the code or the finding descriptions themselves.

```bash
cd vulnerability-prediction
# download the dataset/ folder of JSON findings from FORGE-Curated first
python3 predictive_testing.py
python3 testPredictiveTesting.py
```
