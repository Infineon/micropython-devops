# MicroPython DevOps

Shared workflows and templates for Infineon's
[MicroPython](https://github.com/Infineon/micropython) repositories.

## Getting Started

### Usage

Reusable workflows and templates have not been added yet. Usage and integration
instructions will be provided as they become available.

### Syncing driver templates

`sync-driver-templates.yml` opens a pull request that adds any file from
`driver-templates/` that is missing in a driver repository. Existing files are
left alone unless they are listed in the `update-files` input, in which case they
are overwritten when they differ from the template. Files listed in the
`ignore-files` input are never created or changed, which suits files customized
for the driver. A file cannot be in both lists.

```yaml
jobs:
  sync:
    permissions: { contents: write, pull-requests: write }
    uses: Infineon/micropython-devops/.github/workflows/sync-driver-templates.yml@main
    with:
      update-files: |
        ruff.toml
        .codespellrc
      ignore-files: |
        CONTRIBUTING.md
        CODE_CONVENTIONS.md
```

Files containing placeholders, such as `CONTRIBUTING.md`, still need their
values in `.template-values.toml` when they are created; avoid listing
`README.md`, which is project specific.

## Contributing

To suggest an improvement or report a problem, [open an issue](https://github.com/Infineon/micropython-devops/issues)
or [open a pull request](https://github.com/Infineon/micropython-devops/compare).

Repository owners are listed in [CODEOWNERS](CODEOWNERS).

## License

This project is licensed under the [MIT License](LICENSE).
