# Pendrive storage location

The data directory is fixed at the following path relative to the root of the mounted
pendrive. Keeping it relative makes the same location work across macOS and Windows,
where the operating system assigns different mount paths or drive letters.

```text
PENDRIVE_DATA_PATH=pendriveData
```

All persistent application data belongs under this directory. The database is stored at
`pendriveData/roll_call.db`; uploaded lesson files use this hierarchy:

```text
pendriveData/
  subjects/<subject>/levels/<level>/modules/<module-id>/
```

Each module directory includes the module name followed by its unique ID, and contains:

```text
  subjects/<subject>/levels/<level>/modules/<module-name>-<module-id>/
    videos/<video-file>
    presentations/<presentation-file>
```

The launcher only uses a mounted volume containing this directory and the Roll Call
storage marker. It does not fall back to a local project directory.