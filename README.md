# env-exporter

A small utility for recursively collecting local environment files while preserving project directory structure.

Run it with:

```shell
python main.py
```

The program asks for a source directory and a directory in which to create
`env-backup`. Press Enter to use the current working directory for either
prompt. Existing `env-backup` directories are excluded from scanning, so
running the exporter repeatedly does not recursively copy previous backups.
