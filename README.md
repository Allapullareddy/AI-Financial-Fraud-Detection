# AI Financial Fraud Detection & Risk Analytics

A Streamlit application for reviewing suspicious credit card transactions. Analysts can score individual transactions or CSV batches, inspect false alerts and missed fraud, and save predictions with their model version in MySQL.

On **56,746 held-out transactions**, Random Forest flagged **84** for review. Of those, **75 were confirmed fraud** and **9 were false alerts**. The model missed **20** of the 95 confirmed frauds.

[Run locally](#run-locally) · [Model results](#model-results) · [Configure MySQL](#configure-mysql) · [Run tests](#run-tests) · [Risk controls](CONTROLS.md)

## Business problem

Fraud reviewers have limited time. A useful model should catch fraud while keeping the number of legitimate transactions sent for review manageable. In this test set, classifying every transaction as legitimate would achieve 99.83% accuracy and miss every fraud case. This project measures both the fraction of fraud detected and the workload created by alerts.

## Run locally

The repository includes trained models and reports. The first demo runs on CPU without MySQL or a separate training step. Use 64-bit Python 3.12 on Windows with the Python launcher installed. Load Joblib files only from trusted sources.

```bat
git clone https://github.com/Allapullareddy/AI-Financial-Fraud-Detection.git
cd AI-Financial-Fraud-Detection
setup.cmd
start.cmd
```

If you downloaded the ZIP, extract it and run `setup.cmd` followed by `start.cmd` in the folder containing `app.py`. Open [the local dashboard](http://127.0.0.1:8501). Press Ctrl+C in the server window to stop it.

### Try a batch prediction

1. Open **Batch Fraud Detection** and select `best_model`.
2. Upload [data/sample.csv](data/sample.csv) and click **Run prediction**.
3. Select **Alerts only** to inspect flagged transactions. Download the visible rows as CSV.
4. If MySQL is configured, save the batch and open **Transaction History** to inspect the records.

The sample contains 10 transactions per class for demonstration. Its class balance differs from the benchmark. **Save writes the entire scored batch**, including rows hidden by filters. Saving a new run creates new records.

## System architecture

```mermaid
flowchart TD
    A[Labelled benchmark] --> B[Validate and deduplicate]
    B --> C[Stratified split]
    C --> D[Fit two classifiers]
    D --> E[Select model and cutoff on validation data]
    E --> F[Save fitted pipelines with Joblib]
    E --> G[Evaluate on held-out test data]
    G --> H[Metrics and charts]
    F --> I[Score transactions]
    J[Edited sample or CSV] --> K[Validate inputs]
    K --> I
    I --> L[Assign alert and risk band]
    H --> M[Streamlit dashboard]
    L --> M
    M -->|Save predictions| N[(MySQL)]
    N -->|Read history| M
```

| Component | Implementation |
| --- | --- |
| Data validation | [preprocess.py](preprocess.py) uses Pandas and NumPy to check the schema and numeric values. |
| Training and evaluation | [train_model.py](train_model.py) fits scikit-learn pipelines. [evaluate.py](evaluate.py) selects cutoffs and computes metrics. |
| Reporting | [charts.py](charts.py) generates Matplotlib and Seaborn figures. |
| Prediction | [predict.py](predict.py) loads fitted pipelines. [risk_analysis.py](risk_analysis.py) assigns review bands. |
| Interface | [app.py](app.py) uses Streamlit and Plotly for interactive analysis. |
| Storage | [database.py](database.py) uses MySQL Connector/Python and parameterized queries. |

## Dataset and preprocessing

The [ULB and Worldline credit card fraud benchmark](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) contains 284,807 transactions over two days. The original file contains 492 frauds, 284,315 legitimate transactions and no missing cells. The [TensorFlow tutorial](https://www.tensorflow.org/tutorials/structured_data/imbalanced_data) provides a [CSV mirror](https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv).

| Field | Meaning |
| --- | --- |
| `Time` | Seconds elapsed since the first recorded transaction |
| `V1` through `V28` | Anonymized principal components |
| `Amount` | Transaction value |
| `Class` | 0 for legitimate, 1 for fraud. Required for training and optional for scoring. |

Scoring requires all 30 input features. Uploads accept up to 10,000 rows. The validator rejects missing features, nonnumeric or nonfinite values, negative time or amount, and invalid labels. Batch scoring retains repeated rows and reports their count.

Training removed 1,081 exact duplicate rows before splitting to reduce overlap between datasets. This left 283,726 records, including 473 frauds. Without a unique transaction identifier, identical records may also represent distinct events.

### Exploratory findings

Fraudulent transactions had a lower median amount than legitimate transactions (9.82 versus 22.00), yet a higher mean (123.87 versus 88.41). Large transactions influenced the mean. The overlap between classes makes amount alone a poor screening rule.

The charts use elapsed hours and log-transformed amounts for visualization. The classifiers use the original 30 features. V14 and V10 ranked highest in the [forest feature importance report](reports/importance.csv). Their anonymized names limit business interpretation.

<details>
<summary>View transaction distributions and feature correlations</summary>

![Class counts, amount distributions and elapsed time by fraud status](reports/patterns.png)

![Feature correlation heatmap for the deduplicated benchmark](reports/correlation.png)

</details>

## Training and model selection

The stratified split uses a fixed seed of 42. It reserves 20% for testing, then 20% of the remaining rows for validation.

| Partition | Rows | Purpose |
| --- | ---: | --- |
| Training | 181,584 | Fit preprocessing and classifiers |
| Validation | 45,396 | Select a cutoff for each model and choose the winner |
| Test | 56,746 | Measure performance after selection |

- **Logistic Regression** uses balanced class weights and a standard scaler fitted only on training rows.
- **Random Forest** uses 64 trees, a maximum depth of 15, a minimum of two samples per leaf and three workers. Each tree draws a 65% bootstrap sample and computes class weights on that sample.

The selection criterion was **F2**, calculated as `5TP / (5TP + 4FN + FP)`. This gives missed fraud more weight than false alerts. Random Forest achieved a validation F2 of **0.8707**, compared with **0.8511** for Logistic Regression. The selected forest cutoff was approximately **0.21846**.

## Model results

Both models were evaluated on the same held-out test set using their respective validation cutoffs.

| Model | Accuracy | Precision | Recall | F1 | ROC AUC | Average precision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Logistic Regression | 99.94% | 83.91% | 76.84% | 0.8022 | 0.9617 | 0.6871 |
| Random Forest | 99.95% | 89.29% | 78.95% | 0.8380 | 0.9550 | 0.8053 |

| Model | Fraud detected | False alerts | Fraud missed | Correctly cleared legitimate cases |
| --- | ---: | ---: | ---: | ---: |
| Logistic Regression | 73 | 14 | 22 | 56,637 |
| Random Forest | 75 | 9 | 20 | 56,642 |

Logistic Regression achieved higher ROC AUC across thresholds. At the selected operating points, Random Forest detected two more frauds and produced five fewer false alerts.

![Confusion matrices for Logistic Regression and Random Forest](reports/confusion_matrix.png)

![ROC and precision-recall curves on the test set](reports/model_comparison.png)

[Full metrics CSV](reports/model_metrics.csv) · [Classification reports](reports/classification.txt)

## Dashboard

| Page | What it shows |
| --- | --- |
| Overview | Test-set counts, fraud rate, selected model and risk distribution |
| Transaction Prediction | Editable examples, model selection, score and alert decision |
| Batch Fraud Detection | CSV validation, risk filters, export and optional database storage |
| Data Analytics | Amount distributions, elapsed-hour trends and feature correlations |
| Model Performance | Validation and test scores, confusion matrices, curves and feature rankings |
| Transaction History | Saved records filtered by date, ID, prediction, actual label and risk band |
| Risk and Compliance | Review guidance, data quality controls and limitations |

Overview displays the held-out benchmark. Saving new predictions updates Transaction History.

## Configure MySQL

This optional setup enables prediction history and model performance tracking. Use MySQL Community Server 8 with `mysql.exe` on PATH. Run these commands from the repository root in Windows CMD.

```bat
mysql -u root -p < sql\schema.sql
mysql -u root -p
```

For a fresh installation, replace the password placeholder before running the following SQL in the MySQL prompt. The performance registration query uses an update clause when a model version already exists.

```sql
CREATE USER 'fraud_app'@'localhost' IDENTIFIED BY 'REPLACE_WITH_LOCAL_SECRET';
GRANT SELECT, INSERT ON financial_fraud_db.* TO 'fraud_app'@'localhost';
GRANT UPDATE ON financial_fraud_db.model_performance TO 'fraud_app'@'localhost';
EXIT;
```

Back in CMD, create the local configuration if needed.

```bat
if not exist .env copy .env.example .env
notepad .env
```

Set `DB_PASSWORD` to the password you chose. Check `DB_USER`, `DB_HOST` and `DB_PORT`. Keep `.env` private. Restart Streamlit after configuration changes.

```bat
.venv\Scripts\python.exe database.py
mysql -u fraud_app -p < sql\queries.sql
```

The [schema](sql/schema.sql) links transactions to predictions by transaction ID. Each save commits both inserts together. The performance table identifies each run by model name and version. If a save fails, export the results and check history before retrying.

## Reproduce the training run

Stop Streamlit and back up the current models and reports before retraining. Run `retrain.cmd` or use these commands after setup.

```bat
call .venv\Scripts\activate.bat
if not exist data\creditcard.csv python download.py
python train_model.py
type reports\model_metrics.csv
type reports\classification.txt
```

The downloader verifies the SHA-256 checksum of the 151 MB CSV. Training regenerates the model bundles, evaluation reports, charts and sample CSV. If MySQL is configured, run `python database.py` again to register the new version.

## Run tests

**All nine tests passed on Windows 11 with Python 3.12 and MySQL 8.0.44**, including a live database insert and retrieval. Retraining reproduced the packaged evaluation metrics.

Run the suite without requiring MySQL. The live integration test will be skipped.

```bat
set LIVE_DB=
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

To include MySQL, run the following after database setup. Each live test run inserts two records marked `integration-test`.

```bat
set LIVE_DB=1
.venv\Scripts\python.exe -m unittest discover -s tests -v
set LIVE_DB=
```

The [test suite](tests/) checks input validation, model fitting and loading, batch scoring, risk boundaries, published metrics, dashboard navigation, offline handling and database operations.

## Risk controls and limitations

The model cutoff determines whether a transaction triggers an alert. Separate, configurable bands help reviewers prioritize cases.

| Default band | Model score |
| --- | --- |
| Low | Below 30% |
| Medium | At least 30% and below 70% |
| High | 70% or above |

For example, a score of 25% exceeds the forest cutoff and triggers an alert while remaining in the low band. These bands are illustrative. Class weighting can affect score calibration, so a score of 25% does not establish a 25% chance of fraud.

The dashboard supports human review and never blocks or approves payments. Two days of anonymized data cannot establish long-term reliability or regulatory compliance. The database records model versions and outcomes, but replaying a decision also requires the original feature values. See [risk and data controls](CONTROLS.md).

## Future improvements

- Evaluate on later time periods to measure performance as transaction patterns change.
- Check calibration and compare alert thresholds against reviewer capacity and investigation costs.
- Track drift and delayed fraud labels by model version.
- Add case review outcomes and an independent approval process for model changes.
