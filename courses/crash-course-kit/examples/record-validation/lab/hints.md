# Validation hints

Read one hint at a time, then return to `starter/exercise.py`.

1. Check the top-level value before accessing a named field. JSON arrays and null are valid JSON but fail this record contract.
2. Check that text is a string before applying a whitespace check. Missing text and a numeric value need an explicit reason.
3. A string containing only whitespace is unusable under this exercise's policy. Inspect a stripped copy without changing the original record.
4. Each invocation returns exactly one outcome. The fixture has five records, and its two accepted plus three quarantined outcomes must total five.
