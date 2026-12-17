# Releasing

Maintainers coordinate publication to PyPI separately. CI builds and checks the
`runorca` wheel and source distribution with read-only access. To reproduce it locally,
run the following from a clean checkout.

```sh
uv sync --locked --all-groups
TAG="v$(uv version --short)" ./scripts/build-release
```

Before publishing, verify that the protected tag points to the reviewed commit on
`main` and matches the package version. Test the built wheel in a clean environment.
Publish the verified distributions using the approved trusted publisher. Never
replace an existing distribution or add publishing credentials to this repository.

## Versioning model

Versions are **derived from commit messages**, not chosen by hand. release-please reads
the [conventional commits] on `main` since the last release tag and computes the next
version:

| Commit prefix | Effect while at `0.x` |
|---------------|------------------------|
| `feat:` | minor bump (`0.1.0` → `0.2.0`) |
| `fix:`, `perf:`, `refactor:`, `revert:` | patch bump (`0.1.0` → `0.1.1`) |
| `docs:`, `chore:`, `style:`, `build:` | patch bump, listed in the changelog |
| `test:`, `ci:` | no release on their own; hidden from the changelog |
| `!` suffix or `BREAKING CHANGE:` footer | minor bump while `0.x`, major once `1.0.0` |

This is `bump-minor-pre-major: true` in `release-please-config.json` — correct for a
pre-1.0 SDK, where a breaking change should not burn the major version.

[conventional commits]: https://www.conventionalcommits.org/

## Verify the release wheel

Before signing or uploading, make sure the final wheel is the only `.whl` file
in `dist/`. Keep the source distribution from `scripts/build-release` there. Run
`./scripts/test-wheel-tls` from the checkout of the release tag without publishing
credentials. Use Go 1.25+ and a `python3` linked to OpenSSL 3.5+ on `PATH`.

The script installs the wheel in a fresh environment and checks API and SSE
connections with both sync and async clients. Stop on failure. Publish the same
wheel without rebuilding it. CI verifies its own build, so a separate publisher
must run this check on its release artifact.

## Consuming the package

Install from PyPI.

```sh
pip install runorca
python -c 'import orca; print(orca.__version__)'
```

Use `runorca==X.Y.Z` to pin a release. For unreleased changes, install
`"runorca @ git+https://github.com/orca-ae/orca-sdk-python@<commit>"`.
If this SDK was previously installed from Git as `orca-sdk`, uninstall that old
distribution first: installing both distributions creates overlapping `orca` files.

Do **not** run `pip install orca-sdk` — that name belongs to an unrelated package on
public PyPI.
