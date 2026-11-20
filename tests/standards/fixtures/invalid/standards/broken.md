---
id: STD-BRK
title: Broken rules
applies_to: [A9]
stack: any
---

### STD-BRK-001 Missing check
- level: `must`
- rule: Seeded: no check.
- rationale: Seeded error.

### STD-BRK-002 Unknown level
- level: `could`
- rule: Seeded: unknown level.
- rationale: Seeded error.
- check: Seeded error.

### STD-BRK-003 Disabled without rationale
- level: `off`

### STD-OTH-001 Wrong area
- level: `should`
- rule: Seeded: area differs from the file id.
- rationale: Seeded error.
- check: Seeded error.

### STD-BRK-002 Duplicated ID
- level: `should`
- rule: Seeded: duplicated rule ID.
- rationale: Seeded error.
- check: Seeded error.

### STD-BRK-4 Bad ID
- level: `should`
- rule: Seeded: ID without three digits.
- rationale: Seeded error.
- check: Seeded error.
