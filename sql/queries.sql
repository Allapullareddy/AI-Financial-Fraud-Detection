USE financial_fraud_db;
SELECT t.*, p.* FROM transactions t JOIN fraud_predictions p USING(transaction_id)
WHERE p.predicted=1 OR p.risk='High' ORDER BY p.probability DESC;
SELECT risk, COUNT(*) AS volume, SUM(amount) AS reviewed_value,
 SUM(actual=1 AND predicted=0) AS missed, SUM(actual=0 AND predicted=1) AS false_alerts
FROM transactions JOIN fraud_predictions USING(transaction_id) GROUP BY risk;
SELECT * FROM model_performance ORDER BY training_date DESC;
