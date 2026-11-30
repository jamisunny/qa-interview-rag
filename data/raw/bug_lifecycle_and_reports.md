---
doc_id: bug_lifecycle_and_reports
title: Bug Life Cycle and Bug Reports
topic: defect-management
level: junior
tags: [bug report, severity, priority, bug life cycle, jira]
source: General QA practice, written for this dataset
language: en
---

# Bug Life Cycle and Bug Reports

## Bug Life Cycle
A typical bug life cycle in Jira: **New → Open (Assigned) → In Progress → Fixed (Resolved) → Ready for QA → Verified → Closed**.
Alternative paths: **Rejected** (not a bug / works as designed), **Duplicate**, **Deferred** (will be fixed later), **Cannot Reproduce**, and **Reopened** if the fix does not work during re-testing.

## Structure of a Good Bug Report
1. **Title (summary):** short and specific — what, where, under which condition. Example: "Checkout: 'Pay' button is disabled when the promo code contains a lowercase letter".
2. **Environment:** build version, OS, browser, device, test environment (stage/dev).
3. **Preconditions:** test data, user role, settings.
4. **Steps to reproduce:** numbered, one action per step.
5. **Actual result** and **Expected result** (with a link to the requirement if possible).
6. **Attachments:** screenshot, video, logs, HAR file, request/response.
7. **Severity and priority.**
A good bug report is reproducible, contains one problem only, and is written in neutral language.

## Severity vs Priority
**Severity** is the impact of the defect on the system (set by QA): Blocker, Critical, Major, Minor, Trivial.
**Priority** is how quickly the defect must be fixed (set by the PM/PO): High, Medium, Low.
Classic examples: a typo in the company name on the home page — low severity, high priority. The application crashes in a rarely used legacy report — high severity, low priority.

## Common Interview Questions About Bugs
- What do you do if a developer says "it works on my machine"? Check the environment differences, give exact steps, data, logs and a video, and reproduce it together if needed.
- What if the bug cannot be reproduced? Collect logs, check the frequency, try other data and environments, record a video; mark it as intermittent with all known details.
- What is the difference between an error, a defect and a failure? A person makes an error (mistake) → it creates a defect in the code → running the defective code can cause a failure.
