# ADR-001: Strictly downward module layering

**Status**: Accepted

Leaf modules import nothing else from the package, so code can parse records without loading the report writer. When two leaves need the same literal, each defines its own constant.
