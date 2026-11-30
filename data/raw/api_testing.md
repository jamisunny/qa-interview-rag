---
doc_id: api_testing
title: API Testing Basics
topic: api-testing
level: junior
tags: [rest, http methods, status codes, postman, json, idempotency]
source: General QA practice and RFC 9110 concepts, written for this dataset
language: en
---

# API Testing Basics

## REST and HTTP Methods
REST APIs work with resources through HTTP methods:
- **GET** — read a resource (safe, idempotent)
- **POST** — create a resource (not idempotent)
- **PUT** — fully replace a resource (idempotent)
- **PATCH** — partially update a resource
- **DELETE** — delete a resource (idempotent)
Idempotent means that calling the method many times gives the same server state as calling it once.

## HTTP Status Codes
- **2xx success:** 200 OK, 201 Created (after POST), 204 No Content (after DELETE).
- **3xx redirection:** 301 Moved Permanently, 304 Not Modified.
- **4xx client errors:** 400 Bad Request (invalid body or a required field is missing), 401 Unauthorized (no or invalid authentication), 403 Forbidden (authenticated but no rights), 404 Not Found, 409 Conflict, 422 Unprocessable Entity (valid JSON but business validation failed), 429 Too Many Requests.
- **5xx server errors:** 500 Internal Server Error, 502 Bad Gateway, 503 Service Unavailable, 504 Gateway Timeout.

## What to Check in an API Test
1. Status code. 2. Response body: structure (JSON schema), data types, values. 3. Headers (Content-Type, caching, CORS). 4. Response time. 5. Negative cases: missing fields, wrong types, too long values, invalid token, access to another user's data. 6. Side effects: the data really changed in the database.

## Tools
**Postman:** collections, environments and variables, pre-request scripts, tests in JavaScript (`pm.test`, `pm.expect`), Newman for running collections in CI.
**Swagger / OpenAPI:** documentation and contract of the API.
For automation: Python + requests + pytest, Java + RestAssured, or Playwright API testing.

## Authentication
Common types: API key, Basic auth, Bearer token (JWT), OAuth 2.0. A JWT has three parts: header, payload, signature. Test token expiry, a wrong signature, and missing roles.
