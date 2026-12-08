# I04 hints

Read one hint, then return to the independent Python task.

1. Separate scoped business identity from normalized content hash. Durable source IDs should survive text changes.
2. Canonicalize the ACL as an explicit principal set, and reject missing scope before generating outputs.
3. Group only matching revision identities. Preserve a receipt-to-canonical mapping rather than dropping repeated exports silently.
4. Keep similarity candidates separate from terminal outcomes. Compare only within the permitted source/access scope, then test another Python process.
