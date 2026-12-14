### Review policy
A missed fraud can create financial loss. A false alert consumes analyst time and may inconvenience a legitimate customer. Review model alerts and high-band cases with independent evidence. Escalate uncertain cases to a second reviewer. Never authorize or block a payment here.

### Score interpretation
Default bands are low below 30%, medium from 30% to below 70%, and high from 70%. These illustrative bands are separate from each validation threshold. Even a low-band case can trigger an alert. Weighted training can distort probabilities. Check calibration on new labelled data before interpreting a score as a likelihood.

### Data and accountability
- Reject incomplete, nonnumeric and invalid inputs to prevent meaningless scores. Investigate repeated rows before saving a batch. Exact matches may represent separate events.
- Record source, UTC time, model version and transaction ID to support investigation. Retain the corresponding model and settings separately before retraining. Inputs V1–V28 are not stored in MySQL, so full replay requires a governed source record.
- Use public benchmark data only. Limit DB access, protect exports, rotate credentials and delete records under an agreed retention policy. Local logs record dashboard failures by type. Keep training logs private.
- Compare labelled misses and false alerts by version in History. Investigate changes in volume, prevalence, precision and recall before deployment. Repeated samples and delayed labels can bias monitoring.
- Two days of anonymized records cannot establish long-term reliability, fairness across groups or compliance. Test on later data, obtain independent validation and document approvals before any operational use.
