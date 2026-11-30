---
doc_id: test_design_techniques
title: Test Design Techniques
topic: test-design
level: junior
tags: [equivalence partitioning, boundary value analysis, decision table, state transition, pairwise]
source: Based on ISTQB Foundation Level concepts, rewritten for this dataset
language: en
---

# Test Design Techniques

## Equivalence Partitioning
Equivalence partitioning divides input data into groups (partitions) that the system is expected to handle the same way. It is enough to test one value from each partition. Partitions can be valid and invalid.
Example: an "age" field accepts values from 18 to 60. Partitions: less than 18 (invalid), 18–60 (valid), more than 60 (invalid). Test values: 10, 35, 70.
The technique reduces the number of test cases while keeping good coverage.

## Boundary Value Analysis
Boundary value analysis (BVA) checks values on the edges of partitions, because developers often make "off-by-one" mistakes (using < instead of <=).
For the range 18–60 the boundary values are 17, 18, 60, 61 (two-value approach). With the three-value approach we also add 19 and 59.
BVA is usually used together with equivalence partitioning: first find partitions, then test their boundaries.

## Decision Table Testing
A decision table shows combinations of conditions and the expected actions. Each column is a rule (a test case).
Example: a discount is given if the user is registered AND the order is more than 100 USD. Conditions: registered (Y/N), order > 100 (Y/N). There are 4 rules; only the rule "Y, Y" gives a discount.
Decision tables are useful for complex business logic with many conditions.

## State Transition Testing
State transition testing is used when the system behaves differently depending on its current state. We draw states, transitions and events, and design tests to cover valid and invalid transitions.
Example: a bank card can be Active, Blocked or Closed. Three wrong PIN entries move it from Active to Blocked. A Closed card cannot become Active again — this invalid transition must also be tested.

## Pairwise Testing
Pairwise (all-pairs) testing is a combinatorial technique: instead of testing all combinations of parameters, we test every possible pair of parameter values at least once. Most defects are caused by one parameter or by the interaction of two.
Example: 3 browsers × 3 OS × 2 languages = 18 combinations, but pairwise needs about 9. Tools such as PICT can generate the set automatically.

## Experience-Based Techniques
Error guessing uses the tester's experience to predict typical errors: empty fields, very long strings, special characters, zero, negative numbers, leap years.
Exploratory testing means designing and running tests at the same time, often in time-boxed sessions with a charter (a short mission for the session).
