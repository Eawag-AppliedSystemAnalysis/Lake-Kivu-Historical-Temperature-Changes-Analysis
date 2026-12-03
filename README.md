# Code for:"Accelerated deep-water warming in Lake Kivu driven by hydrothermal heat inputs"

## Overview

This repository contains the analysis scripts required to reproduce the analyses and figures presented in the manuscript.

## Repository structure

```text
├── manuscript_results/
│   ├── Paper_figures.ipynb
│   ├── Results_SS_scenario/
│   │   └── README.md
│   └── Results_CI_scenario/
│       └── README.md
│
├── scripts/
│   └── [Jupyter notebooks for scenario preparation and estimations]
│
├── src/
│   └── [Supporting Python modules and functions]
│
├── requirements.txt
└── README.md
```

### Directory descriptions

- **`manuscript_results/`**: Contains `Paper_figures.ipynb`, the main notebook used to reproduce the manuscript figures, together with the directories for the required Kivu-Simstrat simulation outputs.
- **`scripts/`**: Contains the Jupyter notebooks used for scenario preparation and supporting analyses.
- **`src/`**: Contains supporting Python modules and functions used by the analysis notebooks.

## Data requirements

The manuscript analysis requires the following datasets, which are maintained separately.

### 1. Observational lake temperature data

Download the final processed observational lake temperature dataset (`annual_mean_temp_profiles.csv`) from the Eawag Research Data Repository (ERIC):

**Source:** [ERIC DOI: To be added]

Place the downloaded CSV file in the `manuscript_results/` directory, retaining its original filename.

### 2. Kivu-Simstrat simulation outputs

Simulate (Download) the lake temperature (`T_out.dat` files) for the following scenarios with (from) the Kivu-Simstrat model repository:

**Source:** [Kivu-Simstrat model repository link: To be added]

- **SS scenario:** `Results_SS_scenario/T_out.dat`
- **CI scenario:** `Results_CI_scenario/T_out.dat`

Place each file in its corresponding directory within `manuscript_results/`:

- `manuscript_results/Results_SS_scenario/T_out.dat`
- `manuscript_results/Results_CI_scenario/T_out.dat`

The two scenario directories contain individual README files with brief instructions.

## Usage and results reproducibility

### 1. Clone the repository

```bash
git clone [repository URL]
```

### 2. Obtain the required datasets

Download and place the observational lake temperature dataset and the two Kivu-Simstrat simulation outputs in their respective directories, as described under [Data requirements](#data-requirements).

### 3. Set up the Python environment

The analysis was developed using **Python 3.11**. Install the required packages listed in `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 4. Reproduce the manuscript figures

Open `manuscript_results/Paper_figures.ipynb` in Jupyter Notebook or JupyterLab and execute the notebook cells all at once or in their intended order to reproduce the manuscript results and figures.


## Contact

For questions concerning the analysis workflows or reproducibility of the results, please contact the corresponding author of the associated manuscript.