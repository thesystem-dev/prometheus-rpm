# Public repository architecture

We prepare a static DNF repository locally and publish it to Cloudflare R2.
A Cloudflare Worker provides the public entry point for browsers and DNF.
The Worker handles the public URLs, and R2 stores and serves the published
files.

```text
Publish  local repository → staging → R2 bucket

Fetch    client → rpms.thesystem.dev (Worker)
         client ← HTTP 307 for a package or metadata file
         client → rpms-r2.thesystem.dev → R2 serves the file
```

Cloudflare is a hosting choice for our public repository. You can generate
and serve the same DNF repository layout on your own infrastructure. See the
[publishing guide](publishing.md).

## Public routes and downloads

`rpms.thesystem.dev` is the client-facing hostname. The
[public index](https://rpms.thesystem.dev) lets you browse binary and source
packages, and the packaged DNF configuration uses
`https://rpms.thesystem.dev/prometheus-rpm/el$releasever/$basearch/` as its base
URL. See the [Quickstart](quickstart.md) for setup.

The Worker uses its R2 binding to serve directory indexes, the public signing
key and the bootstrap RPMs. The stable bootstrap aliases resolve to a versioned
release RPM for each Enterprise Linux major version, so the first-install URL
stays the same when that package changes. The Worker can also build a
subdirectory listing from the objects in R2 when there’s no stored index for it.

For versioned RPMs and files under `repodata/`, the Worker returns an HTTP 307
redirect to `rpms-r2.thesystem.dev`. For example,
`/prometheus-rpm/el9/x86_64/repodata/repomd.xml` on the public hostname maps to
`/el9/x86_64/repodata/repomd.xml` on the download hostname.

The redirect keeps the public URL layout in the Worker and lets the R2 custom
domain deliver the file bytes directly. The trade-off is one extra request.
The client gets the destination from the Worker, then fetches the file from
the download hostname.

## Repository generation and publication

We build, sign and verify the RPMs locally, then generate repository metadata
from the packages we intend to publish. This keeps the package set and its
metadata under our control before we hand the files off for distribution.
We synchronise the finished repository through a staging directory to R2.

The packaged DNF configuration enables RPM signature checks. The repository
metadata is unsigned. See [RPM signing](signing.md) for how we sign and verify
packages.

## Caching and retention

The download hostname uses
[Cloudflare’s default cache behaviour](https://developers.cloudflare.com/cache/concepts/default-cache-behavior/).
The files have different caching characteristics.

- **`repomd.xml`** is the index DNF uses to find the other metadata files. It
  changes at the same URL and is served dynamically.
- **Checksum-named metadata**, such as `*-primary.xml.zst`, gets a different
  name when its contents change. Cloudflare can cache these files by URL.
- **Versioned RPMs** aren't necessarily immutable. Rebuilding or re-signing a
  package can change its contents without changing its filename. We don't apply
  a separate cache policy to RPM downloads.

Our local generation and pruning tools determine which older RPMs and metadata
we keep. Publication mirrors that selection to R2 and removes objects that have
dropped out of the staged tree. A client using an older copy of `repomd.xml`
may still request the checksum-named metadata it lists and then the RPMs listed
in that metadata. Keeping those files together helps those clients continue to
use the repository.
