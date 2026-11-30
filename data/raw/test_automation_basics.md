---
doc_id: test_automation_basics
title: Test Automation Basics
topic: automation
level: junior
tags: [test pyramid, selenium, playwright, page object, flaky tests, ci]
source: General QA practice, written for this dataset
language: en
---

# Test Automation Basics

## What to Automate
Good candidates: regression tests, smoke tests, data-driven tests, tests that are run often, and stable functionality. Bad candidates: one-time tests, very unstable UI, usability and exploratory testing.

## Test Automation Pyramid
The pyramid recommends many fast unit tests at the bottom, fewer API/integration tests in the middle, and a small number of slow UI (end-to-end) tests at the top. An "ice-cream cone" (mostly UI tests) is an anti-pattern: slow, expensive and flaky.

## UI Automation Tools
**Selenium WebDriver** — a classic tool, supports many languages and browsers. **Playwright** — a modern tool with auto-waiting, built-in tracing and API testing. **Cypress** — JavaScript, runs inside the browser.
Locator strategies: prefer stable attributes such as `data-testid`, then id, then CSS; avoid long absolute XPath.

## Page Object Model
Page Object Model (POM) is a design pattern where each page is a class with locators and methods (for example `LoginPage.login(email, password)`). Tests use these methods instead of raw locators, so when the UI changes, you update only one class.

## Flaky Tests
A flaky test sometimes passes and sometimes fails without code changes. Causes: hard-coded sleeps, missing waits, shared test data, test order dependency, unstable environments. Solutions: explicit waits, independent test data, isolation, retries only as a temporary measure.

## Automation in CI/CD
Tests run automatically in a CI pipeline (GitHub Actions, GitLab CI, Jenkins) on every pull request or nightly. Reports: Allure, JUnit XML. A failed pipeline blocks the merge.
