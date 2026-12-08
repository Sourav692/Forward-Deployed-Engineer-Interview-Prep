# Compose review: separate key

Keep this closed until submission. [The mock reviewer key](../../mock/reviewer-key.md) explains A/B defects and expected boundaries. The reference compose.yaml restores service DNS/internal database port, /ready, external volume ownership, and the correct PostgreSQL data path while retaining non-root execution, loopback publication and dependency health ordering.

Run the same probe with --candidate pointing to this compose.yaml and --check. Its fixed project directory resolves the supplied local configuration. A passing model does not establish live persistence or backup recovery. Never delete history to repair a wrong mount path.
