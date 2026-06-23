# Triage Guide

## Critical

Do not publish or release until the finding is resolved. Examples include tracked secret files, private keys, and token-looking values.

## High

Fix before accepting untrusted contributions or advertising the project broadly. Examples include broad workflow permissions or dynamic code execution.

## Medium

Important maintainer hygiene. These findings may not block publication, but they reduce trust or make the repository harder to maintain.

## Low

Useful improvements that make the project more predictable for contributors.

## Secret Rotation

When Repo Preflight flags a likely credential:

1. Revoke or rotate the credential at the provider.
2. Remove the value from the repository.
3. Add an ignore rule or environment-based setup instructions.
4. Consider history cleanup if the repository was already public.
