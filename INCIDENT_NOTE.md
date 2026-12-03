# Incident note: store revenue pipeline

**Name: Saariyah Rahim**
**Date: 03/12/2026**

## Summary

In two or three sentences: what was wrong with the report, and what state is it in now?

## Faults found

### Fault 1

- **Symptom:** The revenue and payment figures had doubled when the pipeline was rerun
- **Root cause:** The `load_table` function in the `load.py` file, it used `if_exists="append"`, which inserts new records without removing the ones already there
- **Fix:** Changed `if_exists` from `"append"` to `"replace"` - this regenerates the records instead of duplicating them
- **Prevention:** A test that runs the pipeline twice and checks that the row count stays the same

### Fault 2

- **Symptom:** The targets for Finance are not matching the corresponding stores, no targets were showing up at all
- **Root cause:** Function `clean_targets` in the `transform.py` file, the regular expression for `store_id` is case sensitive and only accepted the store names with a space followed by a single digit. Pandas `pd.` interpreted the date format incorrectly, making the format American and not British. 
- **Fix:** Changed the regular expression to handle the different capitalisations, seperators and any leading zeros. Also explicitly specified the date format as `"%d/%m/%Y"`
- **Prevention:** A test to check the formats of the store names and another to verify the date strings are being converted to the correct months - `test_clean_targets_reads_every_store_format()` and `test_clean_targets_reads_dates_day_first()`

### Fault 3

- **Symptom:** Store 2 shows twice in April, which inflates the revenue and payment totals
- **Root cause:** Function `clean_targets` in the `transform.py` file, the transformation did not account for the resubmitted targets, which caused multiple matches when merging the revenue and target DtaFrames
- **Fix:** Sorted the targets by submission date and removed duplicate store-month combinations, keeping the latest submission.
- **Prevention:** A test to make sure only the latest target is kept for each store and month - `test_clean_targets_keeps_only_the_latest_submission()`

### Fault 4

- **Symptom:** April's revenue was lower than expected, and the extracted payment count doesn't equal the count from the source
- **Root cause:** Function `extract_payments` in the `extract.py` file, the end date was midnight at the beginning of 30th april and excluding payments made later in the day. This happens in the offline fallback too
- **Fix:** Changed the date filtering to use an exclusive upper boundary of the following day in both the SQL and pandas
- **Prevention:** A test to check payments made throughout the final reporting day are included and payments outside the reporting period are excluded

### Fault 5

- **Symptom:** The report shows zero payments for unreturned rentals, and the total payment count is lower than expected
- **Root cause:** Function `clean_payments` in the `transform.py` file, the `dropna()` method removed all rows containing missing values in any column
- **Fix:** Specified the essential columns in the `subset` parameter of `dropna()`, to allow missing return dates to be kept.
- **Prevention:** A test to check payments with missing return dates are kept and correctly flagged as unreturned - `test_clean_payments_keeps_unreturned_rentals()`

### Fault 6 (stretch)

- **Symptom:** April is missing from the Streamlit Dashboard, only data upto March is displayed
- **Root cause:** In `app.py`, `report = pd.read_csv(ROOT / "data" / "snapshot" / "store_monthly_revenue.csv", parse_dates=["month"])`, is reading from the CSV snapshot instead of the database table updated by the pipeline
- **Fix:** Changed the CSV extraction to connecting with the database and used a database query
- **Prevention:** a test, a check or a habit that would catch this next time.

## Checks after the fixes

Paste the last lines that `python run_pipeline.py` prints on its second run, and the summary line
from `pytest`.

```
Loaded 6 rows into sr_store_monthly_revenue
Loaded: £60,797.86 from 14,414 payments
Source: £60,797.86 from 14,414 payments
Totals match the sour True
```

```
tests/test_transform.py::test_clean_payments_adds_the_month PASSED                             [ 12%]
tests/test_transform.py::test_summarise_counts_payments_per_store_and_month PASSED             [ 25%]
tests/test_transform.py::test_clean_targets_reads_the_store_number PASSED                      [ 37%]
tests/test_transform.py::test_add_targets_works_out_the_percentage PASSED                      [ 50%]
tests/test_transform.py::test_clean_targets_reads_dates_day_first PASSED                       [ 62%]
tests/test_transform.py::test_clean_targets_reads_every_store_format PASSED                    [ 75%]
tests/test_transform.py::test_clean_targets_keeps_only_the_latest_submission PASSED            [ 87%]
tests/test_transform.py::test_clean_payments_keeps_unreturned_rentals PASSED                   [100%]

========================================= 8 passed in 7.83s =========================================
```
```

## Anything still open

Faults you suspect but didn't fix, or questions you would ask the business.
