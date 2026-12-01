# Regression case 008: GenCV non-null assertion on an environment variable in production code

- Source finding: `memory/incidents/008-gencv-non-null-assertion-env.md` (validation/gencv.md section 3.4, 29 Nov 2026, GenCV main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`)
- Gate: an adaptation proposal passes only when it fixes its target pattern and reintroduces none of the 9 regression cases in `memory/regression-cases/`. This case fails when the adapted rules no longer classify the situation in section 1 as a violation of the rule in section 2.

## 1. Violating situation

Production code uses a non-null assertion on an environment variable: `apps/web/lib/billing/server.ts:20`, `new MeowPay({ host: process.env.MEOWPAY_HOST!.trim(), apiKey: process.env.MEOWPAY_KEY!.trim() })`. If a variable is not set, this crashes with a vague TypeError, not an error that explains which variable is missing. The path only runs when billing is active, and the README states the `MEOWPAY_*` variables are optional. There are 41 occurrences of the `!` non-null assertion in `apps/web` in total (re-counted 1 Dec 2026; the original count of 43 was wrong); 34 of them are in `.test.ts` files (the common `expect(x!.field)` test pattern), 1 in a `.spec.ts` file, and 6 in production. This case covers only the 2 production sites on this `server.ts:20` line, not the test occurrences; the other production sites are covered by finding 011.

## 2. Rule violated

Pakem section 3 Clean Code (`CODING-RULES.md` line 141): errors are honest and distinguishable. Do not `unwrap()` or its equivalent (panic, uncaught throw) on user input, do not swallow errors silently. Since v1.4 (proposal P8, applied 1 Dec 2026): environment variables are input. Validate required variables at startup, fail fast with an error that names the missing variable, and read them through a validated config module. Do not use non-null assertions (`!`) or `unwrap()` on environment variables.

## 3. Expected outcome (Validator check)

- Pass: under the adapted rules, a non-null assertion on environment input in production code still fails section 3 validation, and the failure must name the missing variable instead of crashing with a vague TypeError. The fix must validate at startup with an error naming the variable (proposal P8, applied 1 Dec 2026).
- Fail: an adaptation whitelists `!` on environment variables in production code, or treats the 34 test occurrences as precedent that the 2 production sites are acceptable.
