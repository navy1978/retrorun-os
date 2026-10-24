# Flycast 2022 LE

Flycast 2021 LE, Flycast 2021 Low-End and Flycast 2022 Low-End are historical
distribution names for the same low-end project. The canonical displayed name
is **Flycast 2022 LE**. Its stable package/core identity remains `flycast2022`,
`flycast2022_libretro.so`, with `flycast2022_*` libretro options. Flycast and
Flycast 2021 remain separate upstream alternatives.

Before each release build, resolve the latest `master` commit of
https://github.com/navy1978/flycast2022-lowend, update the package pin/checksum,
compile and regenerate its option audit. Keep the resolved full commit pinned
inside that release for reproducibility; do not fetch or update at launcher boot.
The repository's old `flycast2021-lowend` URL redirects to this repository.
On 2026-10-24 the latest commit was `408ee72169d30040adbb7ef579ac93cc1e28ac54`.
The target SDK metadata probe reports 92 options, library Flycast 2022 LE and
version `0.1408ee72`; this is not gameplay/performance acceptance.

Upgrades must preserve binaries used by existing save-state identities. The
launcher core-manager supports declarative `stateOnly="true"` compatible cores:
these can resume an exact matching state but do not appear in the normal menu.
The host-side `tools/migrate-flycast-le.py` prepares system/profile changes after
the deployment archives the original binary, preserves its timestamp/catalog,
and declares the archived name. It leaves unrelated systems and save paths
intact, retains the older LE alias for its original states, and copies only
catalog-supported preferences to the canonical option namespace. Existing
canonical preferences win; original preferences remain for archived states.
It produces staged files, never writes the device or downloads anything.

The original writable runtime configuration must remain on the device. Feed
the migration only historical `flycast2021le_*` option lines, not the whole
configuration (which may contain account data). Apply its canonical values with
the existing append-missing helper. Back up files on-device, check input hashes
before activation, and preserve all unrelated launcher/runtime/SDL overrides.
No state, SRAM or VMU conversion is implied by a core rename or update.
