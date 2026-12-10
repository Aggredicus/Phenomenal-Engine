# Phenomenal Engine plugin pilot

Source-only, single-player local adapter for technical testing. It does not
deploy an MCP endpoint, install a ChatGPT plugin, publish saves, authenticate
GitHub users, or provision compute. Do not expose it on the internet.

The startup menu offers The Great Labyrinth of Egypt, The Orbital Swarm Trail,
and Create your own world. Resume uses the local campaign identifier.
The custom prototype accepts four bounded text fields (title, premise,
starting location and role); it is not yet the full mod authoring pipeline.

Run from the repository root with Python 3.11+:

    python -m unittest discover -s tests -p test_plugin_pilot.py -v

These tests use explicitly synthetic local consent fixtures, temporary local
directories and actual Engine steps. They do not accept terms on behalf of
any real player. For a real local playtest, display the full current draft
covenant from LocalPilot.terms(), explain its unverified local status, and
collect explicit private storage selection, intended private GitHub
destination, account reference, and all four acknowledgements before create.
A private local receipt does not verify a GitHub account or repository.
No remote writes are made.

## Transport-independent interface

- startup(): adventure menu and explicit capability flags.
- terms(): draft agreement, exact digest and data disclosure.
- create(): fresh local save, requires current digest and all acknowledgements.
- status(): verified local resume, no turn advance.
- preview(): strict engine assessment, bound to action and state version.
- turn(): one Engine step, atomic local save and readback; duplicate keys do
  not reroll. Requires a matching preview and state version.

Only a trusted local operator may choose the root. Do not pass user-controlled
paths or unvalidated mod JSON. The pilot is not multi-user, not a concurrency
boundary across processes, and not an authenticated save service.

## Release gates

Before a hosted plugin: complete semantic source review; finalize the consent
and privacy model for private service storage; implement authenticated,
per-player authorization, database transactions, resource caps and observer
projection; implement MCP transport and test against a real ChatGPT client.
The current engine scene packet includes world state; review all fields for
spoilers before exposing it. Custom world creation is intentionally limited
until a strict declarative compiler and additional security tests exist.
Do not advertise public one-click play until those gates pass.
