---
doc_id: testing_levels_and_types
title: Testing Levels and Testing Types
topic: testing-fundamentals
level: junior
tags: [unit, integration, system, acceptance, functional, non-functional, regression, smoke, sanity]
source: Based on ISTQB Foundation Level concepts, rewritten for this dataset
language: en
---

# Testing Levels and Testing Types

## Testing Levels
- **Unit (component) testing** checks a single function, method or class in isolation. Usually written by developers.
- **Integration testing** checks the interaction between modules or services (for example, the backend and a payment provider).
- **System testing** checks the whole system against the requirements in an environment close to production.
- **Acceptance testing** (UAT) checks whether the system is ready for the business and the users. Alpha testing happens at the vendor side, beta testing with real users.

## Functional and Non-Functional Testing
Functional testing checks WHAT the system does: features, business rules, inputs and outputs.
Non-functional testing checks HOW WELL the system works: performance (load, stress, endurance), usability, security, compatibility, reliability, accessibility.
Example: "the user can transfer money" is functional; "the transfer page opens in less than 2 seconds for 1000 users" is non-functional.

## Smoke, Sanity and Regression Testing
- **Smoke testing** is a quick check of the most important functions after a new build. If smoke fails, the build is rejected and deeper testing does not start.
- **Sanity testing** is a narrow, focused check of a specific fix or feature after a small change.
- **Regression testing** checks that new changes did not break existing functionality. Regression suites are the best candidates for automation.
- **Re-testing (confirmation testing)** checks that a specific fixed defect is really fixed.

## Black-Box, White-Box and Grey-Box
Black-box testing is based on the specification, without knowledge of the code. White-box testing is based on the internal structure (statement and branch coverage). Grey-box testing uses partial knowledge of the internals, for example the database schema or API contracts.

## Static and Dynamic Testing
Static testing finds defects without running the code: reviews of requirements, code reviews, static analysis (linters, SonarQube). Dynamic testing runs the software. Static testing is cheaper because defects are found earlier ("shift-left").
