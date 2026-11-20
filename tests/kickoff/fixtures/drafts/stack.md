---
id: STD-STK
kind: standard
title: Project technology
version: 1
applies_to: [A4, A5, A7, A8]
stack: TypeScript, Node.js, React
---

# Project technology (`STD-STK`)

## Rules

### STD-STK-001 TypeScript for application code
- level: `must`
- rule: Application code is written in TypeScript with the compiler settings of
  `tsconfig.json`.
- rationale: Detected in `tsconfig.json` and confirmed by the stakeholder in
  Review and approval (`W0.5`).
- check: New source files under `src/` are `.ts` or `.tsx` files.

### STD-STK-002 Jest for automated tests
- level: `should`
- rule: Automated tests use Jest.
- rationale: Detected in `package.json` (`devDependencies`).
- check: New tests run with the Jest configuration of the project.
