# dyad.ink website

[Rev A](https://dyad.ink/) and [Rev B](https://dyad.ink/rev-b.html) share [one template](index.html) and [stylesheet](style.css). Keep revision-specific content inside matching REV and END REV comments. [Progress entries](progress.json) take precedence over Git history.

From a full clone with the Rev A history, run these commands at the repository root.

```sh
mise exec -- python site/build.py
mise exec -- python scripts/test_site.py
mise exec -- python -m http.server 8829 --bind 127.0.0.1 -d site/_build
```

Open [Rev A](http://127.0.0.1:8829/) and [Rev B](http://127.0.0.1:8829/rev-b.html). The [Pages workflow](../.github/workflows/pages.yml) builds and tests both pages and their downloads on pushes to main. Edit the sources here, since every build replaces `_build/`.
