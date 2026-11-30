# DiaEquity AI
County-level diabetes resource allocation research prototype for Illinois. Built with Python, pandas, NumPy, SciPy HiGHS, Plotly and Streamlit.

## Run
Python 3.11 recommended. `pip install -r requirements.txt`, then `streamlit run app.py`. The included processed data enable the app without downloading raw inputs. For Streamlit Community Cloud, select `app.py` as entry point.

## Reproduce research
Open DiaEquity_AI.ipynb in Google Colab. Upload CDC PLACES County Data 2025 release CSV (2023 records) from https://www.cdc.gov/places/ and the HRSA AHRF dashboard Excel export from https://data.hrsa.gov/topics/health-workforce/ahrf (Clinicians, 2023, M.D. County Level File, Primary Care, All population, Illinois). Run in order. Raw inputs are not included. County geometry is from https://github.com/plotly/datasets/blob/master/geojson-counties-fips.json. The notebook has been edited to harmonize La Salle before merging; raw-input rerun has not been tested here.

## Evaluation
Default $1M scenario: optimized priority funding 70%, proxy score 47.61, zero-recorded-MD county funding 16%, Gini 0.754. Baselines are unconstrained. The proxy is not clinical effectiveness; no held-out validation or cost savings claims. The optimization is deterministic mathematical programming, not trained ML. Weights and constraints are illustrative, not official policy. County-level estimates and MD-only workforce measures can miss actual access and need. Human review is essential.

## Attribution
CDC PLACES; HRSA AHRF (AMA Physician Professional Data); Plotly county boundaries. Python libraries as listed in requirements.txt. AI assistance (ChatGPT) was used for coding and documentation; author should review and disclose according to competition rules.
