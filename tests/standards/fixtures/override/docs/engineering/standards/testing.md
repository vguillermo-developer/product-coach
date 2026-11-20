---
id: STD-TST
title: Testing (project)
version: 1
applies_to: [A4, A5, A8]
stack: python
---

# Testing (project replacement)

### STD-TST-001 Tests for each story acceptance criterion
- level: `must`
- rule: Every story acceptance criterion has a pytest test.
- rationale: The project runs pytest only.
- check: Each criterion maps to a pytest test id.

### STD-TST-101 Coverage does not decrease
- level: `should`
- rule: Line coverage of changed packages does not decrease.
- rationale: Keeps the project coverage trend.
- check: The coverage report shows no decrease for changed packages.
