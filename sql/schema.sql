CREATE DATABASE IF NOT EXISTS financial_fraud_db;
USE financial_fraud_db;
CREATE TABLE IF NOT EXISTS transactions (
 transaction_id CHAR(36) PRIMARY KEY, amount DOUBLE NOT NULL, transaction_time DOUBLE,
 actual TINYINT NULL, source VARCHAR(40), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 CHECK(actual IN (0,1)), CHECK(amount>=0)
);
CREATE TABLE IF NOT EXISTS fraud_predictions (
 prediction_id BIGINT AUTO_INCREMENT PRIMARY KEY, transaction_id CHAR(36) UNIQUE,
 predicted TINYINT NOT NULL, probability DOUBLE NOT NULL, risk VARCHAR(10),
 model VARCHAR(50), version VARCHAR(40), predicted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 INDEX(predicted_at), FOREIGN KEY(transaction_id) REFERENCES transactions(transaction_id)
);
CREATE TABLE IF NOT EXISTS model_performance (
 model VARCHAR(50), version VARCHAR(40), accuracy DOUBLE, precision_score DOUBLE,
 recall_score DOUBLE, f1 DOUBLE, roc_auc DOUBLE, average_precision DOUBLE,
 training_date DATETIME, PRIMARY KEY(model,version)
);
