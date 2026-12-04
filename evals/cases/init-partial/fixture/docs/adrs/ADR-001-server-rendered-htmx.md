# ADR-001: Server-rendered pages with HTMX

## Status
Accepted

## Context
The app is a teaching codebase; participants should read one language end to end.

## Decision
FastAPI routes return Jinja2 pages and HTMX fragments, never JSON.

## Consequences
No client-side build step; every interaction is a server round trip.
