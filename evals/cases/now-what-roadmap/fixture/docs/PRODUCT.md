# Product

> **Source**: docs/case-brief.md

## Vision

Stride is one class-booking service for an independent chain of eleven gyms in three cities. Members book and cancel from their phone instead of phoning the front desk or signing a paper list, so popular classes stop filling by who is nearest the list and places nobody uses go to someone who wants them.

## Target Users

- **Member**: books, cancels, and joins a waiting list for classes at any gym without calling anyone.
- **Instructor**: knows who is coming and records who came.
- **Gym manager**: plans the schedule and sees how classes are used.
- **Front-desk staff**: stops spending two hours a day on bookings and cancellations.

## Value Propositions

- Members get a fair, phone-first way to book a place.
- The chain gets back the third of booked places that go unused today.

## Product Principles

- Members first: when a choice trades member convenience against staff convenience, members win.

## Non-Goals

- **No native apps.** Members book from the phone's browser. Rejected 2026-11-30, docs/case-brief.md interview.
- **No personal-training bookings.** Rejected 2026-11-30, docs/case-brief.md interview.

## Proportionality

- **Stage**: prototype
- **Scale**: about 14,000 members and 40 instructors · eleven gyms · one deployment · one maintainer
- **Standing technical non-goals**: no multi-tenancy, no microservices

## Roadmap Themes

- **Class booking with waiting lists** – members book from their phone; live at the two pilot gyms before summer
- **Memberships and ten-class cards** – bookings draw on what a member has bought
- **Attendance and the no-show rule** – booked places get used
- **Schedule planning and reporting** – managers run the schedule from the service

## Success Metrics

- Front-desk time on bookings falls from about two hours a day to minutes.
- Unused booked places fall well below a third.

## Open Questions

- Which payment provider contract covers purchases made in the service.
