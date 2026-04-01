# Ecommerce API Study

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-API-green)
![Status](https://img.shields.io/badge/Status-Learning%20Project-orange)

This repository contains a study project built during my backend learning journey. The goal is to practice API design, project organization, and separation of responsibilities through a simple ecommerce domain.

## Overview

The API was structured around four main contexts:

- clients
- products
- cart
- orders

The project follows a layered organization with:

- `presentation`: HTTP routes and request/response schemas
- `application`: use cases
- `domain`: entities and domain exceptions
- `infrastructure`: in-memory database and repositories

This is still a basic version focused on learning. The main flows are implemented, but there is still room for stronger validation, error handling, tests, and persistence improvements.

## Implemented Flows

The project currently includes the basic API flow for:

- create, list, get, and delete clients
- create, list, get, delete, and stock update for products
- list cart, add item, remove item, and adjust quantity
- create, list, get, and cancel orders

Additional improvements implemented during the study process:

- centralized HTTP error handling with domain-based exceptions
- shared error response documentation for FastAPI routes
- initial API route tests for clients, products, carts, and orders
- order creation flow with client/product validation and stock checks
- order items using product price snapshot at order creation time

The application uses an in-memory fake database to keep the project simple while practicing architecture and endpoint flow end-to-end.

## Repository Structure

Main directories:

- `app/`: application source code
- `tests/`: automated tests
- `docs/`: project notes and supporting documentation

Important files:

- `main.py`: project entry point to run the FastAPI app with Uvicorn
- `app/main.py`: FastAPI app creation and router registration
- `pyproject.toml`: project configuration and dependencies
- `PROJECT_STRUCTURE.md`: quick guide to the repository layout

## Environment

This project uses `uv` to manage the environment and dependencies.

Install dependencies with:

```powershell
uv sync
```

## Running The API

Run the project with:

```powershell
uv run .\main.py
```

After starting the server, the API should be available at:

- `http://127.0.0.1:8000`
- `http://127.0.0.1:8000/docs`

## Tests

Run the test suite with:

```powershell
uv run pytest
```

Current test focus:

- route-level API behavior
- HTTP status codes and error payloads
- core happy paths for the main resources
- key edge cases around cart and order flows

## Project Notes

This repository was built as a study exercise, but with attention to project structure and maintainability. The main learning focus was not only implementing endpoints, but also understanding how routers, schemas, use cases, repositories, and domain models connect in a layered API.

The project intentionally stops before turning into a full production-ready ecommerce. Some improvements were identified during development, but they were intentionally not pushed further in order to preserve the challenge scope and keep moving to the next exercise.

## Scope Boundary

This project was used as an API learning challenge, so part of the exercise was also deciding where to stop.

The main goals were already achieved:

- practice layered API organization
- connect routers, schemas, use cases, repositories, and domain entities
- improve HTTP error handling
- add route-focused tests
- exercise business-rule thinking beyond basic CRUD

Some ideas were intentionally left as future improvements instead of being fully implemented here:

- strengthen order creation rules even further
- stop trusting client-provided prices in cart flows
- define clearer behavior for dependent data when deleting a client
- revisit whether order responses should expose cancellation state
- deepen automated test coverage and contract validation
- evolve the project from in-memory persistence to a real database approach

That decision was intentional, not unfinished by accident. The objective of the challenge was learning through implementation, review, and architectural refinement, not turning the exercise into a full ecommerce platform.
