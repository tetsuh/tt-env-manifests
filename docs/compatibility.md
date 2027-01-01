# Compatibility and provenance

This document records where each catalog entry came from and how it was
validated.

## Validation levels

- **Catalog validated**: filename, schema, restricted OS grammar, and immutable
  pins pass automated checks.
- **Install validated**: `tt-env install` completed on the listed OS and
  architecture.
- **Hardware validated**: representative workloads completed on the listed
  Tenstorrent hardware.

Catalog validation does not imply install or hardware validation.

## OS manifests

### Ubuntu 22.04 (`manifests/ubuntu-22.04.env`)

- **Provenance:** Official Tenstorrent APT repository documentation at
  <https://ppa.tenstorrent.com/> states the signed source
  `https://ppa.tenstorrent.com/ubuntu/` with a `jammy` source line and lists
  Ubuntu 22.04 compatibility. The manifest supplies the base URL unchanged to
  tt-env-go's native repository adapter; actual consumer repository
  configuration and installation remain unvalidated here.
- **Repository metadata:** The jammy `Release` index was fetched on 2026-08-12
  (date `Wed, 12 Aug 2026 12:32:22 UTC`, SHA-256
  `12d8efac93eb95fa875795ca13c087108cb59e8a1abe08782c87841e3baddd3d`); its
  `Packages.gz` SHA-256 is
  `d7712087618331412aa45afaf9a50079d598e47b789db171cbf2c60bf3632de9`.
  Decoded amd64 metadata contains `tenstorrent-dkms`, `tt-smi`, `tt-flash`,
  `tt-topology`, and `tt-metalium`.
- **Validation:** Catalog/schema validated. No installation or hardware
  validation was performed in this repository.

### Ubuntu 24.04 (`manifests/ubuntu-24.04.env`)

- **Provenance:** The same official source documentation describes a `noble`
  source line and states Ubuntu 24.04 compatibility. The manifest supplies the
  base URL unchanged to tt-env-go's native repository adapter; actual consumer
  repository configuration and installation remain unvalidated here.
- **Repository metadata:** The noble `Release` index was fetched on 2026-08-12
  (date `Wed, 12 Aug 2026 12:31:40 UTC`, SHA-256
  `7f677f1e2638f9d7a3b5509d7ca2103607762c212e5c7934071729c6f5c9690d`); its
  `Packages.gz` SHA-256 is
  `8792e615fe8783bb27f0a9a0191d5f3f1f50f01fa9c48f83e1028238cb49a843`.
  Decoded amd64 metadata contains the same five Tenstorrent package names.
- **Validation:** Catalog/schema validated. No installation or hardware
  validation was performed in this repository.

The generic mappings `cmake`, `ninja-build`, and `zlib1g-dev` use the Ubuntu
package names documented for jammy and noble at <https://packages.ubuntu.com/>.
The manifest values are consumer mappings only; repository signing, package
installation, and hardware compatibility remain separate validation stages.
The signed jammy/noble source-line behavior is upstream documentation, not
codename construction or resolution currently implemented by tt-env-go.

## Stack releases

The upstream tt-metal release table at commit
[`d92d211`](https://github.com/tenstorrent/tt-metal/blob/d92d2113baeb140ed4e6b7a6665aaf8756f95df2/README.md#latest-releases)
records firmware `19.2.0`, KMD `2.5.0`, and TT-SMI `3.0.38` for `v0.67.0`,
`v0.67.4`, and `v0.68.0`. The release manifests preserve those component
versions. GitHub's official release and package APIs were queried on 2026-08-13
to verify stable release status, archive checksums, image tags, and immutable
image digests.

These historical entries intentionally leave `system_packages` and
`python_packages` empty because the cited upstream sources do not establish the
complete package pins required by tt-env-go v0.1.1. Consequently, tt-env-go
v0.1.1's pinned Ubuntu `USE_SYSTEM_PACKAGES=true` installation plan rejects
these entries before installation; their catalog and immutable container
metadata remain available. Package pins must not be inferred from component
compatibility versions.

tt-env-go after v0.1.1 (unreleased `main`) resolves unpinned system and Python
packages to the candidates available at install time and records the resolved
versions in an install-time lock at `versions/<release>/manifest.json`
([tetsuh/tt-env-go#96](https://github.com/tetsuh/tt-env-go/pull/96),
[tetsuh/tt-env-go#98](https://github.com/tetsuh/tt-env-go/pull/98)). With that
consumer, entries with empty package objects install; the lock, not this
catalog, records what was installed.

### tt-metal v0.67.0 (`releases/0.67.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.67.0),
  published 2026-03-21. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.67.0)
  reports `tt-metalium.tar.gz` SHA-256
  `5c3ef352c6fab65576144fbf00893a846e009b553fc35d99c977e0c680477919`.
- **Container provenance:** Official GHCR package versions pin tag `v0.67.0`
  for the [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/749903197)
  at digest `sha256:39f92aa795c28b1836947300d6556c7e3a7ccdba12e9aa60b3ad3be05df2e5c8`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/749925506)
  at digest `sha256:df7c675f80c4adc8bfd97d9a0da18b2ea86542c903bade2d71f7a9e8f9092fd8`.
- **Validation:** Catalog/schema validated. No installation or hardware
  validation was performed in this repository.

### tt-metal v0.67.4 (`releases/0.67.4.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.67.4),
  published 2026-03-28. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.67.4)
  reports `tt-metalium.tar.gz` SHA-256
  `ae3964dfd1c454fb7cfcd52bd521e703b7b6083ca363d748a3d5d74eb1123408`.
- **Container provenance:** Official GHCR package versions pin tag `v0.67.4`
  for the [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/763862109)
  at digest `sha256:2cc5bcf40755597bde650980be6d15fa6898f2f19ce712fd1074e6d2c5201581`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/763883651)
  at digest `sha256:05c568161f72bd4b64e77ab6fb0ea51110ef12b2d1b6df557c698bc1fb54ed3e`.
- **Validation:** Catalog/schema validated. No installation or hardware
  validation was performed in this repository.

### tt-metal v0.68.0 (`releases/0.68.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.68.0),
  published 2026-04-11. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.68.0)
  reports `tt-metalium.tar.gz` SHA-256
  `ae9d041fec2acc4be7de455f57873047772f06624f18f6074bf7e3a5e429a67b`.
- **Container provenance:** Official GHCR package versions pin tag `v0.68.0`
  for the [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/789552822)
  at digest `sha256:1d811ad04e5d212ebe6436edfbfde979d43c5fa7600880baad8b2059b9c1510b`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/789610716)
  at digest `sha256:be2275a89d4209be0f42d91081b851acfd3ac0938fe5ce035997da0eda8ba2f4`.
- **Validation:** Catalog/schema validated. No installation or hardware
  validation was performed in this repository.

For the following releases, the exact tagged source's `INSTALLING.md` pins the
same installer arguments: KMD `2.5.0`, firmware `19.2.0`, and TT-SMI
`v3.0.38`. GitHub's official release and package APIs were queried on
2026-08-13 to verify release status, archive checksums, image tags, and image
digests. Releases `v0.70.0` and `v0.71.1` are explicitly marked prerelease by
the upstream API and are excluded from this stable catalog.

### tt-metal v0.69.0 (`releases/0.69.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.69.0),
  published 2026-05-04. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.69.0)
  reports `tt-metalium.tar.gz` SHA-256
  `83a930938b2e532fff494f5981adc9133fb40abd107819f7e739d4c48548feef`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/cf7232ab47227167f091c3c3cf6fdbed63c8b51c/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.69.0` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/839471194)
  at `sha256:7598666e0b099e5a2cd77f5e579c2ed2f2c6f514cf3013eb25c2c5ff1b3f7b19`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/839504506)
  at `sha256:48d938159be63b73cffe16f0cef116ff7dff1334e956f288ea8b55d38bf96c8d`.
- **Validation:** Catalog/schema validated. No installation or hardware
  validation was performed; the package-pin limitation above applies.

### tt-metal v0.70.1 (`releases/0.70.1.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.70.1),
  published 2026-05-15. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.70.1)
  reports `tt-metalium.tar.gz` SHA-256
  `07d60a7a4b48eb2f46540a2a15941adcd07ac91e337cfdb762bbb019baa11a4e`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/80180b9d7d07ea9fcc99f723d4d46fe7a0b233bd/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.70.1` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/867005919)
  at `sha256:ead7b800bdb6bebb9425c377222314447c5b2052f6e8b1e3c9caa1818cb7d8c4`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/867061499)
  at `sha256:02151bea82bc345afe6171b72d9232332d90699f550e6c5b35a645fa19569b3e`.
- **Validation:** Catalog/schema validated. No installation or hardware
  validation was performed; the package-pin limitation above applies.

### tt-metal v0.71.2 (`releases/0.71.2.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.71.2),
  published 2026-05-28. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.71.2)
  reports `tt-metalium.tar.gz` SHA-256
  `5c88b0ca14cb68bcb2e458bb8ad16aa83d6357f41f12f4b65026bf342dd755a1`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/25891d3d9b7350752f18189ea1fe5620de2cf518/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.71.2` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/899769548)
  at `sha256:8e32440a458bcff3b804916ddd917d22532594b72696b5bc1618bf0eec7a9274`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/899844130)
  at `sha256:788e877ae073bb7dd933d997e9ae5dc0bddd7227f7ebb14baf4f4b44709d14ee`.
- **Validation:** Catalog/schema validated. No installation or hardware
  validation was performed; the package-pin limitation above applies.

### tt-metal v0.72.0 (`releases/0.72.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.72.0),
  published 2026-06-09. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.72.0)
  reports `tt-metalium.tar.gz` SHA-256
  `b1537186de0184f6701233ec7ea3ed3e6ea3390f1b37fe37b8c6f728c89a8c20`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/ba9340e3a45ac5ba51c752a49341f2def28d0514/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.72.0` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/927646942)
  at `sha256:44d92ec1ce77b9ba7f11a76630b3a2a046879565f5f9fb1a185b70a3e86010bb`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/927669495)
  at `sha256:39f400743f061ba29a43e2cfee7f0b5b6ed7345da6b55f7f04ff16f7430fd5c5`.
- **Validation:** Catalog/schema validated. No installation or hardware
  validation was performed; the package-pin limitation above applies.

For `v0.73.1` through `v0.83.0`, the exact tagged source's `INSTALLING.md`
pins KMD `2.8.0`, firmware `19.8.1`, and TT-SMI `v5.0.0`. GitHub's official
release and package APIs were queried on 2026-08-14 to verify stable release
status, archive checksums, image tags, and image digests. For `v0.76.0` through `v0.83.0`
the same APIs were queried on 2026-12-06.

### tt-metal v0.73.1 (`releases/0.73.1.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.73.1),
  published 2026-06-26. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.73.1)
  reports `tt-metalium.tar.gz` SHA-256
  `76a332092546a5f57f6ba6d5bf9af74f5f5bafdb99ee7d9eb940ea491c4e1236`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/ec685d2af0a5374016b76f67b5677a12b360988a/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.73.1` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/977601966)
  at `sha256:4da56a245da7886696052a0b0df038a4eecdac51b2fad03ca6e297748dd462db`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/977638107)
  at `sha256:1bae987b68349454ee96d1214d4eede9908705a764b36b4750937f16fd658f2e`.
- **Status and validation:** Historical. Catalog/schema validated. No
  installation or hardware validation was performed; the package-pin
  limitation above applies.

### tt-metal v0.74.0 (`releases/0.74.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.74.0),
  published 2026-07-14. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.74.0)
  reports `tt-metalium.tar.gz` SHA-256
  `ed3e7593db862795b84cd2862e8405f6c4d4bb7f690848cea6a1aeac8434f3cc`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/c49bb7625e6a495337483353a5228339fece2c11/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.74.0` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/1027550092)
  at `sha256:fb114849bef0c626e4d0bdbc86dcad94704c447a41b0506c5dd2770ed460d189`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/1027575359)
  at `sha256:583c339905dfdc83a3ff8de6b0d63a650182d6c04e19f543eda16241730ba532`.
- **Status and validation:** Historical. Catalog/schema validated. No
  installation or hardware validation was performed; the package-pin
  limitation above applies.

### tt-metal v0.75.0 (`releases/0.75.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.75.0),
  published 2026-07-30. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.75.0)
  reports `tt-metalium.tar.gz` SHA-256
  `fb0be71209ba7d8b3032fa76969b1c8c58494c53ddcf9bb4829579556a560d06`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/d9a68815f5fcf08a5bfbffb6f1f811823fba8edd/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.75.0` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/1083150525)
  at `sha256:5215587b1e3887f22f7dcd890c3ff4e23a58cd8e0beeb7569528b8ac2ccae621`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/1083198580)
  at `sha256:8aadbbaabcc3e293cb656d9fd1ecf6c755738055decc391380f9784276ccec67`.
- **Status and validation:** Initial catalog current supported release (now historical).
  Catalog/schema validated. No installation or hardware validation was
  performed; the package-pin limitation above applies.

### tt-metal v0.76.0 (`releases/0.76.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.76.0),
  published 2026-08-11. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.76.0)
  reports `tt-metalium.tar.gz` SHA-256
  `5922c5083aebfe229e8c2aea9df0f4a7f74d24f6f4b477da57bb12d8659baf0e`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/e99f0cf7cfaea277ecc9ef1a3f010225fdb073f3/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.76.0` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/1119337358)
  at `sha256:1fb27ac763aaf6715abf4dad17629d9e65b9499ed350992bef59030faeb63196`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/1119362500)
  at `sha256:dfd7133bc60a475a5412dd3985a49d4b32c6bf86d60ce72079c4c0d6e8ff6fec`.
- **Status and validation:** Historical.
  Catalog/schema validated. No installation or hardware validation was
  performed; the package-pin limitation above applies.

### tt-metal v0.77.0 (`releases/0.77.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.77.0),
  published 2026-08-18. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.77.0)
  reports `tt-metalium.tar.gz` SHA-256
  `ea2464295d0dc39a28012c75375de9c62dfe16a286e7f41fdff4e2847399674c`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/9f9cd4fd590f4b606bd0981a4fe0b6403eb38ec9/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.77.0` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/1146437071)
  at `sha256:248f4c1de7f8e88a7c8d936348c3c0bb1792115e71a8f32c9c54252baa4f83a3`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/1146517367)
  at `sha256:523f8dba28412a27df5a7029acce454c961b0dfd6ab2702b4e68735b67835002`.
- **Status and validation:** Historical.
  Catalog/schema validated. No installation or hardware validation was
  performed; the package-pin limitation above applies.

### tt-metal v0.78.0 (`releases/0.78.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.78.0),
  published 2026-09-05. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.78.0)
  reports `tt-metalium.tar.gz` SHA-256
  `ae2468d3a80bc78aebc7bceecc5595a438f4409d81b666fe169cc070223ff97e`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/a3a9fb4229a045ad9361b4e39ad854b491346ea9/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.78.0` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/1212120990)
  at `sha256:e025f350eb31dfc7e1441067f37c681c74eed3f505324ac00b4228b04bc59d1b`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/1212380133)
  at `sha256:9c18b185b663f5cf1a2208e3d7291898520d11f1b1a6dc216e7f059d7378af12`.
- **Status and validation:** Historical.
  Catalog/schema validated. No installation or hardware validation was
  performed; the package-pin limitation above applies.

### tt-metal v0.79.0 (`releases/0.79.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.79.0),
  published 2026-09-18. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.79.0)
  reports `tt-metalium.tar.gz` SHA-256
  `c53c9f82334ab7ede53191b3555b3e08cd1ceb1a5078a2befcf6f431ac1634bd`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/de546d3b146758714d900f11b218c8f9c805f410/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.79.0` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/1263506489)
  at `sha256:62191d6097077a0d5625143494eb8c0e75f2721cdc9bf03045a5308efcb1b38d`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/1263541089)
  at `sha256:a46adce236f97b2fee2d00db20f29522e1c8a8c4375b17214def57838c1bfc36`.
- **Status and validation:** Historical.
  Catalog/schema validated. No installation or hardware validation was
  performed; the package-pin limitation above applies.

### tt-metal v0.80.0 (`releases/0.80.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.80.0),
  published 2026-10-14. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.80.0)
  reports `tt-metalium.tar.gz` SHA-256
  `b5c5ff495121d045d7af57f38d1077ecf7d0cafb6a443bda1a797590a50f7abb`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/978f93b56e36b68318d11ecf7b101085a81d718e/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.80.0` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/1384599259)
  at `sha256:03b6b0904f736ceb7d205748631881977434add46dc0694c9f0fb15bceb4328d`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/1384674393)
  at `sha256:b06087983cadc0d10a7007b63e50f4c1b7a4508fca9963b451af90b7f012c7ad`.
- **Status and validation:** Historical.
  Catalog/schema validated. No installation or hardware validation was
  performed; the package-pin limitation above applies.

### tt-metal v0.81.1 (`releases/0.81.1.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.81.1),
  published 2026-10-23. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.81.1)
  reports `tt-metalium.tar.gz` SHA-256
  `ac8f78416fd2182664647352e777f8764a74f96be3517b67753f3a9e8af83951`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/d80d9482a418cf04ddcbeecf6adb67010d3091e6/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.81.1` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/1433764493)
  at `sha256:cb3424f61410438d2a923c1360baeabb2e3b9c78061b6bad668cc49abeccdd3f`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/1433759307)
  at `sha256:78279cbba532454c86aa688ebd7ec0dad463cbc256add296589fde8938ea6550`.
- **Status and validation:** Historical.
  Catalog/schema validated. No installation or hardware validation was
  performed; the package-pin limitation above applies.

### tt-metal v0.82.0 (`releases/0.82.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.82.0),
  published 2026-11-17. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.82.0)
  reports `tt-metalium.tar.gz` SHA-256
  `dc91bf9378a7f4357506a731a6f2eab91858eeed78d82c23229a74a394525909`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/bfc3f70fd49af2cbdc7d8263ad288daaf6eed049/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.82.0` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/1577866082)
  at `sha256:a1cbabc51f630154653bf5f87527e061954053bd9e9ab144dbf7dcf0f8553541`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/1577938837)
  at `sha256:7fd87fbbec689b9546039f3e060f42fe0cf798d0c71a186bd4362edd508dc818`.
- **Status and validation:** Historical.
  Catalog/schema validated. No installation or hardware validation was
  performed; the package-pin limitation above applies.

### tt-metal v0.83.0 (`releases/0.83.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.83.0),
  published 2026-11-25. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.83.0)
  reports `tt-metalium.tar.gz` SHA-256
  `b7c1e7fed075621155e73859fe35955b6705de6e9055a38d1ce2f8a422bc7c47`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/87f9a228a061449fd6aa1614bbd1f9206c56962c/INSTALLING.md#option-1-tt-installer-script-recommended)
  supplies the recorded KMD, firmware, and TT-SMI installer versions.
- **Container provenance:** Official GHCR versions pin tag `v0.83.0` for the
  [Ubuntu 24.04 runtime](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64/1636990215)
  at `sha256:d00281197aaf0ef07145e83dbc8e22dd55f3bf42e386a7749a2d365ff63f5f84`
  and the [Ubuntu 22.04 models image](https://github.com/orgs/tenstorrent/packages/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64/1636945955)
  at `sha256:503558f665e4c0f84cd4e12587b3cb8f07ccc64102b300374b26e7d65a85af37`.
- **Status and validation:** Historical.
  Catalog/schema validated. Install validated on 2026-12-06 on Linux Mint 22.1
  (Ubuntu 24.04 `noble` base), x86_64, with tt-env-go `main` at `886c7fc`
  (`tt-env install 0.83.0 --upgrade --force`). Its lock recorded KMD
  (`tenstorrent-dkms`) `2.12.0`, `tt-topology` `1.2.20`, `tt-smi` `6.8.1`,
  `tt-flash` `4.2.0`, and `tt-umd` `0.9.17`. These are the versions available
  at install time, not upstream `INSTALLING.md` pins, and are not recorded as
  catalog pins. No hardware validation was performed.

### tt-metal v0.84.0 (`releases/0.84.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.84.0),
  published 2026-12-09. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.84.0)
  reports `tt-metalium.tar.gz` SHA-256
  `3ebcd466290301c78d575bfc11a8667955a66fa2675538ea999b0f462f2d3afd`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/c40b7c5b1500895aee617f38621179d2c3d513e4/INSTALLING.md#option-1-tt-installer-script-recommended)
  pins KMD `2.8.0`, firmware `19.8.1`, and TT-SMI
  `5.0.0` for the installer.
- **Container provenance:** On 2026-12-18 the official GHCR registry resolved
  tag `v0.84.0` of the
  [Ubuntu 24.04 runtime](https://github.com/tenstorrent/tt-metal/pkgs/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64)
  to `sha256:46fd415231660ae59a0db182a20a6687abba9dfe94970ed24c8e7e88e484279b`
  and of the [Ubuntu 22.04 models image](https://github.com/tenstorrent/tt-metal/pkgs/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64)
  to `sha256:192bda27de29d5ca4fa53392c286c085a8d48092a9901bea932c4b5f47d5fad6`.
- **Status and validation:** Historical.
  Catalog/schema validated. No installation or hardware validation was
  performed; the package-pin limitation above applies.

### tt-metal v0.85.0 (`releases/0.85.0.json`)

- **Upstream release:** [GitHub Release](https://github.com/tenstorrent/tt-metal/releases/tag/v0.85.0),
  published 2026-12-22. The official
  [release API](https://api.github.com/repos/tenstorrent/tt-metal/releases/tags/v0.85.0)
  reports `tt-metalium.tar.gz` SHA-256
  `e7d022291c33a5a777e7dcf310b393362b44a5a1b270a0c1772dce55e884a936`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/tenstorrent/tt-metal/blob/e92523a87503cb99a64c72cadb8f886449848662/INSTALLING.md#option-1-tt-installer-script-recommended)
  pins KMD `2.8.0`, firmware `19.8.1`, and TT-SMI
  `5.0.0` for the installer.
- **Container provenance:** On 2027-01-01 the official GHCR registry resolved
  tag `v0.85.0` of the
  [Ubuntu 24.04 runtime](https://github.com/tenstorrent/tt-metal/pkgs/container/tt-metal%2Ftt-metalium-ubuntu-24.04-release-amd64)
  to `sha256:e54639f406e291d47f8abc120afa4dce1323c64c01fc160cc37df8e516b2b7ba`
  and of the [Ubuntu 22.04 models image](https://github.com/tenstorrent/tt-metal/pkgs/container/tt-metal%2Ftt-metalium-ubuntu-22.04-release-models-amd64)
  to `sha256:7eaac5adeb8ce8ec3ebbe738590e7e583d9401cad472e7900ff2dafd6ad4e634`.
- **Status and validation:** Current catalog supported release (upstream latest at publication).
  Catalog/schema validated. No installation or hardware validation was
  performed; the package-pin limitation above applies.

<!-- catalog-status:begin -->
The catalog covers stable `v0.67.0` through `v0.85.0`. `v0.85.0` is the
designated current supported release and the other entries are historical;
`v0.75.0` was the initial catalog's current supported release. Upstream
prereleases are not catalog entries. Changing the supported-release designation
requires a catalog update.
<!-- catalog-status:end -->
