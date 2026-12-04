# Contributing

Thanks for helping improve this code for MicroPython drivers.
Contributions can include bug fixes, documentation
improvements, examples, and support for additional device functionality.

## Before you start

- For bugs or feature ideas, check the existing [issues]({{REPO_URL}}/issues) first. Include enough detail to reproduce a bug, such as the board, {{DEVICE_NAME}} variant, MicroPython version, {{BUS}} setup, and observed output.
- For security concerns, follow the instructions in [SECURITY.md](SECURITY.md) rather than filing a public issue.
- Please follow the [Code of Conduct](CODE_OF_CONDUCT.md) in all project spaces.

## Make a change

1. Fork the repository and create a branch for your change.
2. Keep changes focused. Preserve compatibility with MicroPython and supported hardware where possible; avoid adding dependencies unless they are needed.
3. If you change driver behavior or add functionality, update relevant documentation or examples.
4. Review your diff and check links in any documentation you changed.

There is currently no automated unit-test suite. Where practical, test driver
changes on a MicroPython-compatible board connected to a {{DEVICE_NAME}} over {{BUS}}.
Include the board, device variant, MicroPython firmware/version, steps, and
results in your pull request. If hardware testing was not possible, say so and
describe any other checks you performed. For example changes, explain any
hardware or host-side setup needed to run them.

For code style, see [CODE_CONVENTIONS.md](CODE_CONVENTIONS.md).

## Open a pull request

Open a pull request against the repository's `main` branch. Describe the
problem and the solution, link related issues, and summarize testing (or note
why hardware testing was not possible). Keep commits and the pull request title
clear and specific. Be prepared to make follow-up changes based on review.