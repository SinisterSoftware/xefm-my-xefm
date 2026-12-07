# My XeFM

Personal Windows customizations for XeFM.

```powershell
xefm ext install github:SinisterSoftware/xefm-my-xefm
```

Check and install updates with `xefm ext outdated my-xefm` and
`xefm ext upgrade my-xefm`. Reload the configuration or restart XeFM after
installation.

For each version, update `version` in `xefm-extension.toml` and tag the
matching commit as `v<version>` (for example, `v0.1.1`). XeFM uses these
root-package tags to discover updates.
