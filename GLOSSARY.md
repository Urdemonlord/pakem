# Pakem Glossary v1.3

This glossary is canonical for Pakem v1.3. English is the source of truth for Pakem, so this glossary is written in English, decided by Arya 30 Nov 2026.

Source: draft in `skill-proof/grilling.md` section 8, restatement in section 3, and `CODING-RULES.md` section 9 (Mahoraga). Canonical terms follow Arya's decisions of 30 Nov 2026.

## Finding (Indonesian: temuan)

A real violation of or failure against a Pakem rule, recorded with its root cause and evidence, not merely a symptom.

Avoid: incident, violation as a loose synonym.

## Adaptation proposal

A draft change to a Pakem rule, adapter, template, or checker, written from a pattern of repeated findings and not applied until it passes validation.

## Confidence threshold

The minimum number of findings with the same root cause before one adaptation proposal may be written. One finding is not enough to make a universal rule.

## Regression case

An old finding reused to prove that an adaptation does not reintroduce a violation that was already fixed.

## Observer

The part of the adaptive system that collects findings from PRs, CI, and reviews, without deciding any change.

## Validator

The part of the adaptive system that proves an adaptation proposal causes no regression, using the rules that are already stable, not the newly changed rules.

## Core Rules

The foundation of Pakem that automatic adaptation must not change: Ponytail, TDD, Security, DDD, and Honest Verification.
