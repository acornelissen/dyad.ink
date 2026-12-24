# Project tools

Run commands from the repository root after [setup](../README.md#rebuild-from-source).

| Task | Command | Details |
| --- | --- | --- |
| Check the project | `mise run check` | [Hardware and mechanical checks](check.sh) |
| Regenerate schematics | `mise run capture` | [Capture workflow](../hardware/) |
| Review fabrication targets | `mise run fab:plan` | [Board review](../docs/rev-b-order.md) |
| Refresh the Rev B notch drawing | `mise run fab:drawing` | [Generator](flex_drawing.py) · [Drawing](../hardware/hinge-flex/hinge-flex-revb-20.5-notch-clearance.pdf) |
| Preview the website | `mise exec -- python site/build.py` | [Preview and tests](../site/) |

## Refresh case downloads

Build all three [cases](../mechanical/) with `mise run case`, `mise run cnc:order` and `mise run case:revb`. Check the outputs before running `mise exec -- uv run --only-group mechanical python scripts/publish-cad.py`.

The script copies selected parts, adds individual Rev A STEP solids and creates Rev B geometry-only 3MFs. Review changed and retired filenames before committing. Update the Rev A H2D project separately if the meshes change. Verify placement, settings and purge volumes, then remove machine data, local paths and sliced toolpaths before publishing.
