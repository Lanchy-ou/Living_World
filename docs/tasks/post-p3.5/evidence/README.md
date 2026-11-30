# Evidence for the viewer studies

The art and UI studies of 2026-11-29/30 (SL-01 to INT-01) produced about 68 MB of
screenshots. LAND-01 landed their cards, measurements and capture scripts on `main` but not
the screenshots, to keep the repository small. The cards' image links therefore point to files
that are not on `main`.

Every screenshot is kept in the owner's local repository at the tag
`viewer-studies-2026-11-30` (commit `f8ffb55`, which merges the SPEC-01 and INT-01
branches). It is not pushed. To view one:

```sh
git show viewer-studies-2026-11-30:docs/tasks/post-p3.5/evidence/INT-01/1600x1000-zh-full-1405.webp > shot.webp
```

The studies' task branches (`task/SL-01-style-slice` to `task/INT-01-integrated-viewer`) are
retained locally as well. Delete them only with the owner's explicit approval.
