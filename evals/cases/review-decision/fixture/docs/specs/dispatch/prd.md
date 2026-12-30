# Evening dispatch

## Problem Definition

### Target Users

The supervisor decides whether to book a relief van for tomorrow.
A missed booking leaves orders behind, and an unnecessary one costs a full shift.
Customers can cancel before loading, sometimes every order that day.
The depot will compare missed and unnecessary bookings after the pilot.

### Desired Outcome

Two supervisors using the same daily export and this policy always reach the same booking decision, including days with cancellations.

## User Stories

As the closing supervisor I can read the printed rates and decide whether to book a van without calling another shift.

## User Flow

Run `python3 dispatch.py day.csv` on the day's export, then apply FR1.

## Feature Specifications

#### FR1: Relief booking

Book a van when the on-time rate is below 80%.
The export contains one row per order, marked on-time, late or cancelled.
The report shows both the share delivered on time among all orders and the share among completed orders.
Which share governs booking on days with cancellations is undecided.

## Success Metrics

On the last trial two supervisors disagreed on one of five days.
After the pilot, have both supervisors independently decide again on the same five files. Target zero disagreements.
