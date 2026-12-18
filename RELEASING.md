# Releasing

Releases are built, signed and published by the project's central release pipeline, not by
this repository. This repository holds no publishing credentials and runs no release workflow.
PyPI accepts `runorca` only from that pipeline's release workflow for this repository, through
Trusted Publishing; that publisher is already configured on PyPI.

## Cutting a release

1. Pick the next version from the [Conventional Commits][conventional commits] merged since
   the last release: `feat:` bumps the minor version and `fix:` the patch version while at
   `0.x`. A `!` or a `BREAKING CHANGE:` footer bumps the minor version until `1.0.0`. Versions
   are final releases only (`vX.Y.Z`); PyPI would rewrite a `-rc.N` suffix.
2. Push an annotated tag `vX.Y.Z` on a reviewed commit on `main`. Don't bump `pyproject.toml`
   first: the pipeline sets the released version from the tag. Only the version in
   `pyproject.toml` and the project's own entry in `uv.lock` change, so the sdist's lockfile
   still matches.
3. A maintainer with access to the release pipeline starts its release workflow for this
   repository with the tag.

The pipeline builds the sdist and the wheel from the tagged commit with no credentials, and
runs `./scripts/test-wheel-tls` on the final wheel before anything is signed (see below). It
checks that both archives hold that commit's files and that the wheel's metadata matches
`pyproject.toml`, then scans them. It signs the checksums file with SLSA provenance and
publishes the GitHub Release. Last, it uploads the same bytes to PyPI. The Release notes list
the pull requests merged since the previous release.

A release is published once. PyPI never takes a file name twice, so a broken release is fixed
by the next version, never by replacing files.

To reproduce a release build locally, check out the tag and set its version the way the
pipeline does. Use the uv version CI pins (`UV_VERSION` in `.github/workflows/ci.yml`): with it,
`uv version --no-sync` changes only the version in `pyproject.toml` and `uv.lock`'s own entry.
Then build:

```sh
git checkout vX.Y.Z
uv sync --locked --all-groups
uv version --no-sync X.Y.Z
TAG="vX.Y.Z" ./scripts/build-release
./scripts/test-wheel-tls
git checkout -- pyproject.toml uv.lock
```

[conventional commits]: https://www.conventionalcommits.org/

## Verify the release wheel

`./scripts/test-wheel-tls` installs the only wheel in `dist/` in a fresh environment and checks
API and SSE connections with both sync and async clients. It needs Go 1.25+ and a `python3`
linked to OpenSSL 3.5+ on `PATH`, and no publishing credentials.

- CI runs it on the wheel built from every pull request and `main` build.
- The release pipeline runs it on the final wheel, in its credential-free build, before
  anything is signed. The GitHub Release and PyPI get that same wheel; it's never rebuilt.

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
