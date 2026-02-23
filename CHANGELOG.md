# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-01-01

### Added
- Initial release
- Dry-run mode (default) — preview changes before applying
- `--run` flag to apply renames
- `-r / --recursive` flag to process subdirectories
- Conflict detection — skips files where the target name already exists
- ANSI coloured output in supported terminals
- Zero external dependencies (stdlib only)
- Full unit test suite
