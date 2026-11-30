---
doc_id: jamipay_qa_handbook
title: JamiPay Internal QA Handbook (fictional company)
topic: internal-policy
level: junior
tags: [jamipay, severity policy, definition of done, release checklist, environments, bug sla]
source: Fictional internal document created for this RAG demo — NOT public knowledge
language: en
---

# JamiPay Internal QA Handbook

## About JamiPay QA
JamiPay is a fictional fintech company that develops a mobile wallet and payment API. The QA team has 7 engineers and works in 2-week sprints. All test cases are stored in Qase, bugs in Jira project JPQA, and automated tests run in GitLab CI.

## JamiPay Severity Policy
JamiPay uses its own severity scale S1–S4:
- **S1 (Blocker):** money is lost or charged twice, a payment fails for more than 1% of users, a security or personal data leak, the app cannot start. Fix SLA: hotfix within 4 hours, the on-call developer is paged.
- **S2 (Critical):** a main flow is broken but there is a workaround, or a payment fails for less than 1% of users. Fix SLA: within 2 working days.
- **S3 (Major):** a secondary feature does not work correctly, wrong texts in legal or financial screens. Fix SLA: within the current sprint.
- **S4 (Minor):** cosmetic UI issues, typos outside financial screens. Fix SLA: backlog, decided by the Product Owner.
Rule: any bug related to money amounts or currency rounding is at least S2.

## JamiPay Definition of Done
A user story at JamiPay is Done only when:
1. Code is reviewed by two developers.
2. Unit test coverage of the new code is at least 80%.
3. All acceptance criteria are tested by QA on the **stage** environment.
4. API tests for new endpoints are added to the regression suite in GitLab CI.
5. No open S1 or S2 bugs are linked to the story.
6. The Product Owner accepted the story on the Sprint Review.

## Environments and Test Data
JamiPay has four environments: **dev** (unstable, for developers), **stage** (main QA environment, refreshed every Monday), **preprod** (copy of production configuration, used for release regression), **prod**.
Test cards: use only cards from the internal "Sandbox cards" page. Card number ending in 0002 always returns "insufficient funds", ending in 0005 always returns "card blocked". Real customer data must never be copied to dev or stage.

## Release Checklist
Releases happen every second Thursday. Before a release QA must:
1. Run the full automated regression on preprod (must be at least 98% green; every failure is analysed).
2. Run the manual smoke checklist "JP-Smoke-30" (30 checks) on preprod.
3. Confirm there are no open S1/S2 bugs for the release version.
4. Get a sign-off from the QA Lead in the #release channel.
The release can be stopped by any QA engineer if an S1 bug is found ("stop-the-line" rule).
