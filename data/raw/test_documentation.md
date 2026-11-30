---
doc_id: test_documentation
title: Test Documentation
topic: test-documentation
level: junior
tags: [test plan, test case, checklist, test strategy, traceability matrix]
source: General QA practice, written for this dataset
language: en
---

# Test Documentation

## Test Plan and Test Strategy
A **test strategy** is a high-level document about the general approach to testing in a project or company (levels, types, tools, automation approach).
A **test plan** describes testing for a specific project or release: scope (in and out of scope), approach, environments, schedule, roles, entry and exit criteria, risks, deliverables.

## Test Case
A test case contains: ID, title, preconditions, test data, steps, expected result, priority, and a link to the requirement.
Good test cases are atomic (check one thing), independent, repeatable, and clear for any team member.
Example title: "Login with a valid email and a valid password opens the dashboard".

## Checklist
A checklist is a short list of things to check without detailed steps, for example "Login: valid data, invalid password, empty fields, password visibility toggle, 'Remember me'". Checklists are faster to write and good for experienced testers and exploratory testing; test cases are better for complex logic, new team members and regulated domains.

## Requirements Traceability Matrix
A traceability matrix (RTM) links requirements to test cases and defects. It shows which requirements are covered by tests and helps to analyse the impact of changes.

## Entry and Exit Criteria
Entry criteria: conditions to start testing (build deployed, smoke passed, test data ready).
Exit criteria: conditions to stop testing (all critical test cases executed, no open Blocker/Critical bugs, agreed coverage reached).
