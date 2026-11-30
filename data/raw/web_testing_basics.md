---
doc_id: web_testing_basics
title: Web Application Testing Basics
topic: web-testing
level: junior
tags: [devtools, cookies, cache, cross-browser, responsive, client-server]
source: General QA practice, written for this dataset
language: en
---

# Web Application Testing Basics

## Client-Server Architecture
A web application has a client (browser, frontend: HTML, CSS, JavaScript) and a server (backend, API, database). The browser sends HTTP requests, and the server returns responses. When you find a bug, check in DevTools whether it is a frontend problem (wrong rendering) or a backend problem (wrong data in the response).

## Browser DevTools for QA
- **Elements** — inspect HTML and CSS, find locators.
- **Console** — JavaScript errors.
- **Network** — requests, status codes, payloads, response time; you can export a HAR file and throttle the network (Slow 3G).
- **Application** — cookies, Local Storage, Session Storage.
- **Device toolbar** — emulate mobile screen sizes.

## Cookies, Sessions and Cache
Cookies are small pieces of data stored by the browser and sent with requests (for example, a session ID). Check: what happens after cookies are deleted, session expiry, the "Remember me" option, Secure and HttpOnly flags.
Cache stores resources to load pages faster. A common bug: after deployment, users see the old version. Use a hard reload or incognito mode during testing.

## Cross-Browser and Responsive Testing
Cross-browser testing checks the application in Chrome, Firefox, Safari and Edge. Responsive testing checks different screen sizes and orientations. Tools: BrowserStack, LambdaTest, DevTools device mode.

## Basic Web Security Checks
QA can check: input validation, XSS (try `<script>alert(1)</script>` in fields), SQL injection signs (`' OR 1=1 --`), access to other users' data by changing an ID in the URL (IDOR), HTTPS everywhere, no sensitive data in URLs or logs.
