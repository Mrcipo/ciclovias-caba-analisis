# Development scripts

Ad-hoc scripts written while building each stage ("etapa") of the project: manual
end-to-end checks, demos and one-off view fixes. They are kept for reference and are
not part of the automated test suite (that lives in `tests/`).

Run them from the repository root as modules so `app` and `etl` are importable:

```bash
python -m scripts.dev.demo_etapa5
```
