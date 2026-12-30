# Changelog

All notable changes to GraphMatrix are documented here. Versions follow
semantic versioning; pre-1.0 releases are alpha.

## [0.0.4] — 2026-12-30

### Added
- **Native Rust GPUI desktop UI is now the default frontend** and the only
  shipped GUI. `graphmatrix` launches the native `graphmatrix-gpui` binary.
- **Bundled release packaging**: Linux AppImage and tarball plus `install.sh`
  curl installer, Windows portable zip and Inno Setup `setup.exe` plus
  `install.ps1`, and macOS DMG bundles. The frozen Qt-free Python sidecar
  (`graphmatrix-bridge`) is discovered next to the UI executable.
- **Area fill controls**: same bordered fill toggle in Layers & Plots and
  Legend; right-click opens the plot color picker with an area-opacity slider.
- **Configurable area opacity** (per plot, default 15%) persisted through the
  bridge, project model, renders and exports.
- **OriginLab import** for `.opj`, `.opju`, `.ogw`, `.ogg` and `.ogm` projects.
- **Plot style picker** in the figure inspector and Graph menu for per-series
  styles (line, scatter, line+symbol, bar, area, step, errorbar, color-mapped
  scatter, heatmap, contour, 3D scatter, 3D surface).
- **Scrollable inspector and sidebar** panels in the GPUI UI.

### Changed
- **Removed the legacy Python Qt/PySide6 GUI and the retired Python
  `gpui-toolkit` UI modules** along with the `PySide6` and `pyqtgraph`
  runtime dependencies.
- Windows/macOS-aware config paths, sidecar discovery and bundled tool lookup.
- Python package and Rust workspace version bumped to **0.0.4**.

## [0.0.3] — 2026-12-25

### Added
- **Native Rust GPUI workbook/worksheet workflow**: explicit **Add New sheet**
  and **New book** controls in the worksheet panel and sidebar; workbook names
  (`BookN`) are real and switchable.
- **Worksheet formula fill**: column context menu → **Fill Column with
  Formula…** dialog asks for first number, last number (inclusive), step, and
  formula of `x` (e.g. `x**2`, `sin(x)`, `2*x+1`), generates values, extends
  rows, updates undo/bridge state, and supports `**` power in the local formula
  parser.
- **Worksheet keyboard navigation**: arrow keys move the active cell and
  auto-scroll the grid to keep it visible.
- **UI zoom preference**: whole-interface percentage zoom (50–200%) that scales
  chrome, widgets, text, figures, and workspaces while keeping pointer mapping
  aligned.
- **Autosave preferences**: status bar shows `Autosave on/off`; Preferences has
  an autosave interval field shown when autosave is enabled.
- **Opt-in area fill**: per-series **Area fill** toggle in Quick Settings and
  the Inspector legend row; demo Signal keeps its subtle fill while new/sample
  plots default to plain lines.
- **Native Import data file browser**: uses the desktop file picker (with a
  manual path fallback if the portal is unavailable).
- **Live MCP bridge for the Rust GPUI window**: the Python sidecar publishes
  `~/.local/state/graphmatrix/ipc-<pid>.json` + Unix socket, supports the
  standard live ops (`ping`, `summary`, `describe`, `run`, `open`, `save`,
  `export`, `screenshot`, `shortcuts`, `ui`), pushes live snapshots (including
  all graph figures) into the window, and adds the `live_ui` MCP tool to drive
  app actions, UI action ids, synthetic keys, sheets/graphs/cells, form fields,
  and read full UI state. Screenshots work on Hyprland via `hyprctl` + `grim`.

### Fixed
- New graphs open centered in the canvas at ~70% of available width with equal
  left/right margins; user pan/zoom is preserved and reset on graph switch.
- Data markers in figures no longer double-scale under UI zoom; markers stay
  aligned with lines and axes.
- Deleting a selected annotation now removes it (keyboard Delete/Backspace and
  inspector trash), and empty annotations no longer render an automatic
  selection box with handles.
- Worksheet wheel/trackpad scrolling works vertically and horizontally with
  fixed column headers.
- Clicking sheets in the left sidebar opens the Worksheet workspace and the
  selected sheet; bottom sheet tabs no longer drop Sheet1 after switching.
- Sheet tab list stays in sync with the project sheets across switches,
  new books, and new sheets.
- Figure markers, page fit, and canvas interaction stay aligned after UI zoom
  and page zoom changes.

### Changed
- Python package and Rust workspace version bumped to **0.0.3**.
- Worksheet cell selection, scrolling, and context menus now keep row/header
  state consistent with the active book/sheet.

## [0.0.2] — 2026-12-24

Alpha release baseline: live GUI/MCP sweep fixes, analysis/import/export
corrections, shortcut validation and editable keybindings, templates,
pipelines, figure-as-code, and docs site. See the GitHub release notes for
`v0.0.2` for details.
