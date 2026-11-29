# Deploy Adapter (Pakem v1.2)

Pakem rules applied to shipping a service as a container image. From `rust-service-container-image` v1.0.0 (Hermes), generalized beyond Rust and ONNX. For the container tool itself, use the official Docker documentation, do not copy it here.

- Pakem version: v1.2 (draft)
- Status: rules taken from the Hermes skill, not yet verified against a Pakem project deploy. The first project that ships with this adapter must confirm them and record the result here.

## Container image

- Build stage and runtime stage use the same base release. A binary linked against a newer libstdc++/glibc fails at link time on an older build image, and at run time with `GLIBC_2.x not found` on an older runtime image. Move both stages together.
- The minimum toolchain comes from the dependency graph, not from your code. Read it from the crate (`cargo tree -i <crate>`) and set the same number in the manifest and the image tag. A `feature 'edition2024' is required` error means the toolchain is too old, bump the image tag, do not pin a transitive crate backwards.
- Pin the CI toolchain to the same version as the image. A floating toolchain ships new lints, `-D warnings` turns them into errors, and CI goes red on a commit that changed no code. On a bump, apply the compiler's own suggestion rather than allowing the lint.
- Install what the build needs in the build stage. A C++ archive needs `g++` (a missing `-lstdc++` error is usually a missing compiler, not a Rust problem) and TLS fetching at build time needs `pkg-config` plus the OpenSSL headers.
- Anything the crate embeds (`include_str!`, `include_bytes!`) must be COPYed into the build stage. A host build passes because the whole tree is present, so this failure only exists in CI. A `.dockerignore` entry for an embedded file breaks the build.
- Verify the image, not the build log. Run it with the env it needs and hit a real endpoint, not only `/health`. Inspect the dynamic deps inside the runtime image (`ldd`, `readelf -d | grep NEEDED`) and compare the glibc ceiling the binary demands against the runtime's (`grep -aoE 'GLIBC_2\.[0-9]+'` on the binary, `strings` does not exist in a `-slim` image).
- Ship from CI, never from the release tag alone. A release must not point at a commit whose CI is red.
- Iterate off the production host. Base-image pulls are GB-scale and failed multi-stage builds leave GB-scale cache layers; a shared prod host fills its disk and takes live services down. Test only the compile stage while iterating (`docker build --target build`), and clean pulled tags plus `docker builder prune` when the Dockerfile stabilizes.

## CI image build and release

From `references/ci-image-build-and-release.md`.

- Registry names are lowercase. `github.repository` preserves the owner's casing and ghcr rejects an uppercase reference, lowercase it before any `docker pull` or `run`.
- Two architectures is a matrix on native runners, not a `platforms:` list. QEMU-emulated Rust builds are 5-10x slower. Push by digest with a per-arch cache scope, or two arch jobs pushing the same tag race and one silently overwrites the other. Assert both platforms from the registry, not from the build log.
- Put the smoke test in a script, executable in git. The mode has to be committed (`git update-index --chmod=+x`, `git ls-files -s` must print `100755`); invoking it with `bash script.sh` hides the bug instead of fixing it. Call the same script from the release job and the PR job.
- Smoke-test the artifact that was actually pushed: pull by digest, the one value that cannot resolve to a different image. Pass values through `env:`, never interpolate `${{ }}` straight into `run:`, a branch or tag containing shell metacharacters then executes.
- A startup that stops at "failed to load model" is a pass: it proves libs, glibc and the entrypoint all work, only the model volume is missing.
- Release gating: merge, wait for CI green on that exact commit, tag it, then create the Release only after both the CI run and the image run are green. If a tag landed on a red commit, move it instead of shipping around it. Deleting a tag that already has a Release turns that Release into an untagged draft.
- Version numbers must agree across crate, tag and image. Bump `version` in the commit that gets tagged; the binary reports the version from the manifest, not from the tag. Do not document an image version before it is published.
