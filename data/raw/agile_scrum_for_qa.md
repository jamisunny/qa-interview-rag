---
doc_id: agile_scrum_for_qa
title: Agile and Scrum for QA
topic: process
level: junior
tags: [scrum, sprint, ceremonies, user story, acceptance criteria, definition of done]
source: Based on the Scrum Guide concepts, rewritten for this dataset
language: en
---

# Agile and Scrum for QA

## Scrum Roles and Events
Roles: **Product Owner** (owns the backlog and priorities), **Scrum Master** (helps the team follow Scrum, removes blockers), **Developers** (everyone who builds the product, including QA).
Events: **Sprint** (usually 2 weeks), **Sprint Planning**, **Daily Scrum** (15 minutes), **Sprint Review** (demo for stakeholders), **Sprint Retrospective** (how to improve the process).
Artifacts: Product Backlog, Sprint Backlog, Increment.

## QA in a Scrum Team
QA takes part from the start: asks questions during backlog refinement, helps to write acceptance criteria, estimates testing effort in planning, tests stories during the sprint (not only at the end), and automates regression.
The "whole team approach" means that quality is the responsibility of the whole team, not only of QA.

## User Stories and Acceptance Criteria
Format: "As a <role>, I want <goal>, so that <benefit>."
Good stories follow INVEST: Independent, Negotiable, Valuable, Estimable, Small, Testable.
Acceptance criteria are often written in Gherkin: **Given** a precondition, **When** an action, **Then** an expected result.

## Definition of Ready and Definition of Done
Definition of Ready (DoR) — conditions for a story to enter a sprint (clear description, acceptance criteria, designs, estimates).
Definition of Done (DoD) — conditions for a story to be considered finished (code reviewed, tests passed, documentation updated). Each team defines its own DoD.

## Kanban
Kanban visualizes work on a board (To Do → In Progress → Testing → Done), limits work in progress (WIP limits), and focuses on continuous flow instead of fixed sprints.
