# Interview guide

## 30 seconds

I built a Python dashboard that flags suspicious credit card transactions. I compared two classifiers using a real benchmark and selected Random Forest on validation data. It caught 75 of 95 fraud cases in a held-out test and raised nine false alerts. I designed the dashboard to show both kinds of error so reviewers can understand what the model misses.

## One minute

A fraud team has two competing concerns. Missed fraud can cost money, and false alarms take time to investigate. My project starts with 284,807 labelled transactions. I removed exact repeats before splitting and trained weighted Logistic Regression and Random Forest pipelines. I used validation F2 to emphasize recall while penalizing false alerts. The selected forest identified 75 frauds from 84 alerts on unseen test data. It missed 20 frauds. In Streamlit I can inspect the confusion matrix, score one example or a batch, and export flagged cases. I also wrote a MySQL logging layer for versioned history. The next step is to test whether the same cutoff works on later transactions.

## Two minutes

I started with the review decision. Which transactions should an analyst investigate, and how much work will that create? Because the data includes confirmed outcomes, I treated this as supervised binary classification. Only about 0.17 percent of records are fraud. A model could look accurate simply by calling everything legitimate.

I checked the schema and missing values, then removed 1,081 exact duplicate rows. I separated 20 percent for testing and reserved part of the remainder for validation. Stratification kept fraud cases in each group. My first pipeline standardized the 30 inputs and fitted weighted Logistic Regression. My second averaged scores across 64 decision trees. I limited depth and sample size to make training practical on a laptop.

For each model I searched validation thresholds using the precision-recall curve. I chose F2 because missed fraud was a priority. The forest won on validation. On the frozen test set, precision was 89.29 percent and recall was 78.95 percent. Nine legitimate cases triggered alerts and 20 frauds went undetected. The regression model had a higher ROC AUC, which shows why the evaluation criterion matters.

In the dashboard I would open Model Performance, show the errors, then score a labelled CSV. The risk bands are configurable review aids. They do not determine the classifier cutoff. I wrote parameterized inserts linking each saved prediction to a transaction and model version. Scoring runs independently if storage fails. I would verify the database locally, validate on later periods and check calibration before considering an operational pilot.

## For a client

Imagine a reviewer receiving 84 alerts. In this historical test, 75 involved fraud and nine were false alarms. Another 20 frauds escaped detection. The tool helps organize work and measure mistakes. A reviewer still needs independent evidence.

## Questions and answers

1. **Why Python?** It lets the same validation and prediction functions serve training scripts, tests and Streamlit.
2. **What does Pandas do?** It loads CSV tables, checks columns, removes repeats and groups amounts by outcome.
3. **Where is NumPy useful?** Vectorized finite-value checks catch invalid numbers across an entire table.
4. **What is a feature?** One input used to score a row, such as Amount or V14.
5. **What is the target?** Class, where 1 means fraud and 0 means legitimate.
6. **What is supervised learning?** Learning a mapping from examples with known outcomes.
7. **Why classification?** The requested outcome has two possible classes.
8. **How does Logistic Regression work?** It applies a sigmoid to a weighted sum of inputs to obtain a score between zero and one.
9. **How does a forest work?** Trees split samples by feature thresholds. Averaging their class scores reduces dependence on one tree.
10. **Why compare them?** A linear baseline helps measure the benefit of nonlinear feature interactions.
11. **What is overfitting?** Learning peculiarities of training examples that fail to generalize. Depth limits and held-out checks help.
12. **Why stratify?** Random small subsets can contain too few fraud cases for useful comparisons.
13. **Why use weights?** Minority mistakes would otherwise contribute little to aggregate loss.
14. **Why scale regression?** Comparable feature magnitudes help optimization and regularization.
15. **What is leakage?** Information unavailable during future scoring influences training, such as fitting a scaler on test rows.
16. **What feature engineering did you do?** I derived elapsed hours and log amounts for analysis. The model retains the original 30 inputs.
17. **Why remove repeats before splitting?** Identical labelled examples could appear on both sides and inflate performance.
18. **What is a confusion matrix?** A table of actual versus predicted labels showing correct decisions and both error types.
19. **What is precision?** The fraction of alerts that were fraud, 75 divided by 84.
20. **What is recall?** The fraction of actual frauds caught, 75 divided by 95.
21. **What is F1?** The harmonic mean of precision and recall, about 0.838 for the forest.
22. **Why F2?** Its formula gives missed positives four times the coefficient of false positives. That choice is illustrative.
23. **What does ROC AUC measure?** How well scores rank a random fraud above a random legitimate case, allowing for ties.
24. **Why average precision?** It summarizes precision across recall increases and highlights the difficulty of rare-positive detection.
25. **What happens when you lower the threshold?** More cases qualify for review. Recall cannot decrease on fixed data, but workload may increase.
26. **Why MySQL?** Relational keys link predictions and transactions while SQL supports filtered history.
27. **What is a JOIN?** It matches related table rows using transaction_id.
28. **Why parameterized SQL?** User values are passed separately from SQL structure.
29. **Why commit both inserts together?** A failed prediction insert should leave no orphan transaction.
30. **How does Streamlit work?** Widget actions rerun Python. Session state keeps scores available while filtering.
31. **How is the project organized?** Separate modules handle validation, training, evaluation, scoring, storage and presentation.
32. **Why Joblib?** It persists the fitted preprocessing and estimator together. Only load trusted bundles.
33. **Can amount alone detect fraud?** The fitted pipeline needs all inputs, and both classes contain overlapping amounts.
34. **What was the biggest modelling challenge?** Severe imbalance made accuracy misleading. I measured precision, recall and actual counts instead.

### PwC risk and compliance practice

35. **What would you show an auditor?** Model version, source, timestamp, threshold, validation method and the linked prediction. Full replay also requires original inputs.
36. **How would you manage drift?** Track changes in input distributions and delayed labelled outcomes by version, then investigate deterioration.
37. **What is data governance here?** Define accepted inputs, restrict access, preserve provenance and establish retention rules.
38. **How would you reduce financial risk?** Compare review capacity, missed amounts and investigation costs on representative data before proposing a cutoff.
39. **Can this establish regulatory compliance?** No. It lacks independent approval, comprehensive access auditing and operational validation.
40. **How do you handle outages?** Report failed saves, export results locally and reconcile history before retrying.

## Implementation challenges

Anonymized features made a simple amount-only form invalid. The editable sample and CSV schema preserve the required inputs. The learned cutoff differed from the risk bands, so the interface separates alerts and scores. The test environment denied MySQL socket binding. Scoring and dashboard tests ran offline, and a live integration test is provided for a configured machine.

## Resume project • Financial Fraud Detection and Risk Analytics

- Validated 284,807 credit card transactions with Python, Pandas and NumPy and removed 1,081 exact duplicate records.
- Trained class-weighted Logistic Regression and Random Forest classification pipelines with stratified validation and F2 threshold selection.
- Evaluated fraud detection on 56,746 held-out transactions, achieving 89.29% precision, 78.95% recall and 0.838 F1 with Random Forest.
- Built a seven-page Streamlit dashboard for financial risk monitoring, batch scoring, data analytics and model evaluation.
- Designed a MySQL schema and parameterized SQL queries for prediction traceability, model version history and data governance.
