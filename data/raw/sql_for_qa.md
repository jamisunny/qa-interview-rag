---
doc_id: sql_for_qa
title: SQL for QA Engineers
topic: sql
level: junior
tags: [select, join, group by, having, database testing]
source: General SQL knowledge, written for this dataset
language: en
---

# SQL for QA Engineers

## Why QA Needs SQL
A QA engineer uses SQL to prepare test data, check that the UI or API really saved the data, find records for reproducing bugs, and check data integrity after migrations.

## Basic Queries
```sql
SELECT id, email, created_at
FROM users
WHERE status = 'active' AND created_at >= '2026-01-01'
ORDER BY created_at DESC
LIMIT 10;
```
Useful operators: `IN`, `BETWEEN`, `LIKE '%@gmail.com'`, `IS NULL`. Remember: `NULL = NULL` is not true; use `IS NULL`.

## JOIN Types
- **INNER JOIN** — only rows that have a match in both tables.
- **LEFT JOIN** — all rows from the left table plus matches from the right (NULL if there is no match). Useful to find "users without orders": `LEFT JOIN orders ... WHERE orders.id IS NULL`.
- **RIGHT JOIN** — the opposite of LEFT JOIN.
- **FULL OUTER JOIN** — all rows from both tables.

## Aggregation: GROUP BY and HAVING
```sql
SELECT user_id, COUNT(*) AS orders_count, SUM(amount) AS total
FROM orders
GROUP BY user_id
HAVING COUNT(*) > 5;
```
`WHERE` filters rows before grouping, `HAVING` filters groups after aggregation.
Classic task — find duplicate emails: `SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1;`

## Data Modification and Safety
`INSERT`, `UPDATE`, `DELETE` change data. Always run `UPDATE`/`DELETE` with a `WHERE` clause and check it first with `SELECT`. Use transactions (`BEGIN ... ROLLBACK`) on shared test environments. Never run modifying queries on production.
