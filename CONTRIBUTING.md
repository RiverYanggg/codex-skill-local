# Contributing

## Local Setup

```bash
python3 -m pip install -e .
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Code Style

- Keep runtime dependencies at zero unless there is a strong reason to add one.
- Keep filesystem operations explicit and conservative.
- Prefer symlinks for enabled project skills; do not copy skill directories by default.
- Preserve non-interactive command behavior for automation.

## Testing

Add or update tests under `tests/` for changes to:

- Library scanning
- Project skill linking or removal
- Metadata writing
- CLI argument behavior
- Sync semantics
