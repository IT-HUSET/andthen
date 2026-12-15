# ADR-001: Strictly downward module layering

**Status**: Accepted

Leaf modules import nothing else from the package, so code can parse records without loading the report writer. Shared constants live above the leaves or are duplicated.
