# AI Financial Fraud Detection & Risk Analytics

A local Python 3.12 portfolio project for risk analysts. Identify suspicious card transactions, measure missed fraud and the workload from false alerts, and retain a versioned review history. Educational demonstration only.

## Windows 11 quick start

Extract the ZIP first. Install 64-bit Python 3.12 with the py launcher. Double-click **setup.cmd** once with internet access, then **start.cmd**. Open http://127.0.0.1:8501 if needed. No GPU, paid service, database or separate training step is needed for the first demo. Only load Joblib files you trust because they can execute code.

Choose Transaction Prediction, select an example and run prediction. For Batch Fraud Detection upload data/sample.csv, filter alerts and download the visible results. The sample deliberately contains 10 examples per class and does not estimate prevalence. Save writes the entire scored batch including filtered-out rows. Rerunning and saving again creates new records.

### Equivalent CMD workflow

Use the directory containing app.py. If creating a destination manually, run the first two commands and copy the extracted project contents there. In VS Code open that folder and choose .venv\Scripts\python.exe as interpreter.

```bat
mkdir "%USERPROFILE%\Financial_Fraud_Detection"
cd /d "%USERPROFILE%\Financial_Fraud_Detection"
py -3.12 -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
if not exist .env copy .env.example .env
python -m unittest discover -s tests -v
python -m streamlit run app.py --server.address 127.0.0.1
```

Stop the server with Ctrl+C. Reopen with start.cmd. See INTERVIEW.md and CONTROLS.md for the demo talk, resume bullets and controls.

## Data and retraining

[Download creditcard.csv](https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv) from the [TensorFlow tutorial](https://www.tensorflow.org/tutorials/structured_data/imbalanced_data). [Original ULB / Worldline benchmark description and terms](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud). Credit the dataset creators and check redistribution terms before publishing any derived data. The 151 MB original is fetched separately. Put it at data/creditcard.csv or use the verified downloader below. No synthetic fallback.

Stop Streamlit and archive existing models and reports before replacing them. Double-click retrain.cmd or use the activated CMD below. Download only if the original is missing.

```bat
if not exist data\creditcard.csv python download.py
python train_model.py
type reports\model_metrics.csv
type reports\classification.txt
python -m unittest discover -s tests -v
```

Training generates all three Joblib bundles, sample rows, held-out scores, metrics, feature rankings and four PNGs. training.txt and tests.txt document the packaged run. Versions use UTC training start times. Reports and examples are additional files so the dashboard works offline. Tests are grouped by workflow.

### Data quality and findings

Time measures seconds since the first record, Amount is the transaction value, V1–V28 are anonymized principal components, Class is the outcome (0 legitimate, 1 fraud). There are no usable identities, locations, calendar dates or merchant categories. Enter all 30 inputs. Amount alone cannot reconstruct PCA values.

- Original 284,807 rows with 492 frauds and 284,315 legitimate cases (0.173% fraud). Zero missing cells. Validate numeric types, finite values, binary labels and nonnegative amount/time. Reject incomplete files for correction instead of guessing PCA values.
- Remove 1,081 exact repeats before splitting to avoid copying examples across sets. Remaining 283,726 rows include 473 frauds (0.167%). Identical events could be genuine repeats. Batch uploads retain and count duplicates for review.
- Fraud median amount 9.82 vs legitimate 22.00, yet fraud mean 123.87 vs 88.41. Large values pull the mean up. Amount alone is unreliable. V14 and V10 ranked highest in forest impurity importance. This does not establish causation.
- patterns.png compares normalized histograms and box plots. Elapsed hour and log(1 + amount) are display transformations only. Do not infer seasonality from two days.

## Architecture and evaluation

preprocess.py validates CSV → train_model.py splits and fits → evaluate.py measures → charts.py renders → Joblib pipelines feed predict.py → risk_analysis.py assigns bands → app.py displays Plotly charts and database.py saves to MySQL. Pandas handles tables, NumPy handles arrays, Matplotlib and Seaborn draw static plots.

Stratify with seed 42 to preserve rare labels. Reserve 20% for testing, then reserve 20% of the remainder for validation (64/16/20 overall). Fit StandardScaler on fitting rows only for weighted Logistic Regression. Tree splits don't need scaling. The forest uses 64 trees, depth 15, 65% bootstrap samples and three workers to limit laptop load. Class weighting increases the cost of minority errors without duplicating rows.

Choose each score cutoff and the winning model by validation F2 (5TP / (5TP + 4FN + FP)). Keep fitted pipelines frozen. Validation F2 was 0.8511 for regression and 0.8707 for the forest. Evaluate both on the same untouched 56,746 test rows after selection. Never retune against these test results.

|Model|Accuracy|Precision|Recall|F1|ROC AUC|Average precision|TP|FP|FN|TN|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Logistic Regression|.99937|.8391|.7684|.8022|.9617|.6871|73|14|22|56637|
|Random Forest|.99949|.8929|.7895|.8380|.9550|.8053|75|9|20|56642|

Always predicting legitimate achieves about 99.83% accuracy with zero fraud recall. The forest caught more fraud with fewer false alerts despite lower ROC AUC. Its cutoff was approximately 0.21846. See reports/model_metrics.csv for full precision.

![Test confusion matrices](reports/confusion_matrix.png)
![ROC and PR curves](reports/model_comparison.png)

Overview and Data Analytics use benchmark test rows for live charts. Model Performance includes both validation and test results. Transaction History covers saved records. Risk and Compliance explains governance. Future work includes chronological evaluation, calibration, drift alerts and independent case adjudication.

## MySQL Community Server 8

Install MySQL Community Server locally and ensure mysql.exe is on PATH. From project root run the following as a DB administrator. Replace the example password token with your own strong password.

```bat
mysql -u root -p < sql\schema.sql
mysql -u root -p
```

```sql
CREATE USER 'fraud_app'@'localhost' IDENTIFIED BY 'REPLACE_WITH_LOCAL_SECRET';
GRANT SELECT, INSERT ON financial_fraud_db.* TO 'fraud_app'@'localhost';
GRANT UPDATE (version) ON financial_fraud_db.model_performance TO 'fraud_app'@'localhost';
EXIT
```

Edit .env using Notepad. Set DB_PASSWORD to the same quoted value. Restart after changes. Never commit .env. The optional database.py --init mode requires schema creation privileges. Use the preceding separate administrator setup for normal operation.

```bat
notepad .env
python database.py
set LIVE_DB=1
python -m unittest discover -s tests -v
set LIVE_DB=
mysql -u fraud_app -p < sql\queries.sql
```

Expect a registration message, then two integration-test records. Register again after retraining. Save uses one transaction for both inserts. If storage fails, keep the CSV export and verify history before retrying.

## Verification and troubleshooting

Python 3.12 Linux run completed training and 8 tests passed. Streamlit AppTest exercised navigation and a prediction. MySQL initialization succeeded but local socket binding was denied, so live connector, grants, inserts and history remain unverified. Run the live test above. Windows launchers, browser file picker and downloads also need local verification.

- Missing py or packages — install Python 3.12, reopen CMD, rerun setup.cmd. Use a fresh extracted folder after moving an existing virtual environment.
- CSV errors — compare headers with sample.csv. Remove blanks and text. Limit to 10,000 rows per upload. Extra columns are ignored.
- Training or model error — restore packaged models and matching reports together or run retrain.cmd. Check logs/application.log and the console. Do not mix scikit-learn versions.
- MySQL 1045 — check password and local account. 1049 or 1146 — run schema.sql. Connection refused — verify the service in services.msc and DB_PORT. Scoring remains available.
- Port occupied — add --server.port 8502 to the Streamlit command.

## GitHub

Create an empty repository in your account. Review staged files for secrets, private exports and dataset permissions. Use your own URL when prompted.

```bat
git init
git add .
git status
git commit -m "Build financial fraud analytics dashboard"
git branch -M main
set /p REPO=Paste GitHub repository HTTPS URL:
git remote add origin %REPO%
git push -u origin main
```

### తెలుగులో

మొదట ZIP తీసి setup.cmd ఒక్కసారి నడపండి. తర్వాత start.cmd తెరవండి. మోడల్ ఇప్పటికే శిక్షణ పొందింది. మళ్లీ శిక్షణ ఇవ్వాలంటే retrain.cmd నడపండి. మోసమైన 95 లావాదేవీల్లో 75 గుర్తించాం. మిగిలిన 20 తప్పిపోయాయి. హెచ్చరిక వచ్చిన 84 లావాదేవీల్లో 9 నిజమైన లావాదేవీలు. అందుకే మోడల్ స్కోరుతో మాత్రమే నిర్ణయం తీసుకోకుండా మనిషి పరిశీలించాలి.
