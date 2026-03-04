# CHANGELOG — HENKATEN BOARD v1.0

All notable features and technical changes in the Henkaten Board system.
Based on comprehensive codebase analysis (current build).

---

## [1.0.0] — Initial Release

### Added

#### Core Architecture & Navigation
- **Multi-module SPA system** with 6 HTML entry points: `index.html` (mode selector), `henkatenadmin.html` (admin dashboard), `dailyassignment.html` (daily assignment board), `membermanagement.html` (member management), `rfid.html` (RFID attendance), `tv1.html` (TV display)
- **Mode selection landing page** (`index.html`) with session expiry check (8-hour auto-logout) and redirect to admin upon valid session, providing entry to Admin Dashboard, Daily Assignment, Member Management, RFID Attendance, and TV Display modules
- **Cross-module real-time synchronization** via `localStorage` `storage` event listeners and `henkaten_last_update` timestamp broadcast; every module listens for assignment/absent data changes to trigger automatic `loadAllData()` refresh
- **Dual persistence layer** using `idb-keyval` (IndexedDB) as primary store with `localStorage` fallback for all critical data (attendance, logs, machine status, member data, photos)
- **Factory/Shift context system** supporting `Factory 2` and `Factory 3 & 4` with independent Shift A/B data contexts; all storage keys are namespaced by `{date}_{factory}_{shift}_{elementId}`

#### Authentication & Session (`henkatenadmin.html`)
- **Login overlay** with username/password form, CryptoJS SHA-256 password hashing, and hardcoded admin user table (admin, sugity, factory roles)
- **8-hour session TTL** stored in `localStorage` as `henkaten_admin_session` with automatic expiry check via `checkSession()` on page load
- **Drawer-based user profile display** showing logged-in user name and role; logout clears session and resets overlay

#### Admin Dashboard (`henkatenadmin.html` — 1,939 lines)
- **Bottom navigation bar** with 5 pages: Dashboard (`page-dashboard`), Machines (`page-machines`), Problem Log (`page-log`), Attendance (`page-attendance`), and Report (`page-report`) with FAB button visible only on Log page
- **Slide-out drawer menu** with links to Daily Assignment, Member Management, RFID Attendance, and TV Display; supports touch-swipe open (right swipe from left edge) and close
- **Pull-to-refresh** gesture detection: swipe down >80px at scroll top triggers full data reload
- **Real-time header clock** updated every second via `setInterval`; factory/shift display in header with one-tap factory picker bottom sheet
- **Factory configuration** defining machine groups, machine names, and per-machine operator circle counts for both Factory 2 (5 groups, 30+ machines) and Factory 3 & 4 (3 groups, 30+ machines) with Key Persons section
- **Fallback member name lists** (`memberDataFallback`) for both factories and both shifts, providing display data when Member Management DB has no entries

#### Machine Management & 4M Status System (`henkatenadmin.html`)
- **Dynamic machine card grid** rendered per factory configuration with per-machine: status lights container, machine name, machine photo upload area, operator circle photo slots, and 4M status dropdown (Normal / Man / Material / Machine / Method)
- **Key Persons section** rendered separately with distinct gradient styling (orange) and crown emoji icon; supports configurable circle counts per key person role
- **Machine photo upload** with date-scoped vs global storage choice (user confirm dialog); photos stored as base64 data URLs in both IDB and localStorage with dual-key lookup (`machine_` and `rectangle_` prefixes)
- **Operator circle photo system** with tap-to-upload, tap-to-view detail sheet (showing member photo, name, machine, shift), and delete capability; auto-loads from Member Management DB photos when available
- **Circle name assignment** (`assignNamesToCircles()`) that maps member names sequentially to all circle slots, rendering initials or DB photos; applies shift-specific styling classes (`shift-a-init` / `shift-b-init`)
- **Assignment visual overlay** (`applyAssignmentVisuals()`) reads `henkaten_assign_` localStorage keys from Daily Assignment module to mark circles as absent (grayscale + dim + red label) or substitute (orange border + label)
- **4M machine lights system** (`updateMachineLights()`) that aggregates problems from both machine status dropdowns and open problem logs, rendering colored dots (🔴 Man, 🔵 Machine, 🟡 Material, 🟢 Method); Man dots auto-suppress when substitute is assigned in daily assignment

#### Problem Log System (`henkatenadmin.html`)
- **Problem log CRUD** with fields: type (4M), location (machine picker auto-populated from factory config), description, start/end time, status (open/closed), cause, countermeasure, PIC
- **Log card rendering** with color-coded status badges (OPEN=red, CLOSED=green), time range display, type badges with per-type coloring, duration calculation, and action buttons (close/reopen, edit time, delete)
- **Quick-add log shortcut** from machine detail sheet: pre-fills machine location and problem type from current status
- **Log badge counter** on navigation showing count of open logs for current date
- **Duration calculator** (`calcDuration()`) computing elapsed time between start and end times

#### Attendance System (`henkatenadmin.html`)
- **Attendance input panel** with numeric inputs for: MP Present, MP Not Present, SPV Leave/Sick/Permission, OP Leave/Sick/Permission
- **Doughnut chart visualization** (Chart.js with `chartjs-plugin-datalabels`) showing attendance breakdown with center value display (present/total) and percentage bar
- **Member Management sync** (`loadAbsenFromMemberMgmt()`) that reads `henkaten_absent_summary_` keys from localStorage broadcast by Member Management module, auto-filling attendance fields and showing sync info banner
- **Bidirectional sync**: attendance inputs saved to IDB on change; synced values from Member Management saved back to IDB for persistence

#### Overall Status Indicator (`henkatenadmin.html`)
- **4-level escalation system** with emoji-based cards (🟢 AMAN, 🟡 PERHATIAN RINGAN, ⚠️ PERHATIAN KHUSUS, 🔴 BAHAYA) driven by composite logic across absent count, machine problems, and open log count
- **Live data panel** showing total absences, MC problem count, and open log count in real-time
- **Status chip** with dynamic color and descriptive text updated on every data change
- **Multi-source aggregation**: reads from attendance inputs, Member Management broadcast, AND Daily Assignment data to determine max absence count

#### Report Summary & Export (`henkatenadmin.html`)
- **Report summary panel** showing total machines, normal status, problem count, and per-4M-type breakdown; counts include both machine status dropdowns AND open problem logs
- **Detailed report table** with all log fields rendered in a sortable table with inline action buttons (close, edit time, delete)
- **Excel export** (`exportDetailedReport()`) via SheetJS/XLSX generating formatted workbook with factory/date/shift metadata header, column headers, and all log data
- **JSON data export/import** (`exportData()` / `importData()`) for full backup/restore of attendance data and problem logs with factory/shift/date metadata

#### Organizational Structure Photo (`henkatenadmin.html`)
- **Org structure photo upload** with date-scoped vs global save option, rendered in a card with click-to-replace functionality

#### Daily Assignment Board (`dailyassignment.html` — 759 lines)
- **Machine assignment grid** showing all machines grouped by factory config sections, each with operator circle slots displaying member names from DB or fallback lists
- **Member status management**: click any member circle to toggle Present/Absent status with absence reason selection (Cuti, Sakit, Ijin, Mangkir, Tugas)
- **Substitute finder modal** (`openSubstituteModal()`) that queries available members from the DB (same factory+shift, active, not already assigned/absent) and renders a searchable, selectable list with photo/initials display
- **Substitute assignment** with visual indicators: absent members shown as grayscale/dimmed, substitutes shown with orange dashed border and distinct styling
- **Save/Discard workflow**: modified assignments tracked with `hasLocalChanges` flag; save persists to `henkaten_assign_` localStorage key; discard confirms and reloads original data
- **Cross-tab broadcast**: on save, triggers `henkaten_last_update` timestamp to notify other open modules (Admin, TV Display) for real-time sync
- **Factory/Shift selector** in header with dynamic reload on change
- **Toast notification system** with success/error/info variants and auto-dismiss

#### Member Management (`membermanagement.html` — 1,150 lines)
- **Member CRUD** with fields: name, NIK/ID, role (Operator/SPV/TL/GL/KY), factory, shift, status (active/inactive), photo
- **Photo upload** for member profiles stored as base64 in member data objects
- **Member card grid** with responsive columns (2/3/4 based on viewport), photo/initials display, role badges with color coding, and absent-today indicator badge
- **Filter system**: factory chips (All / Factory 2 / Factory 3&4), shift chips (A / B), and text search input for name filtering
- **Statistics row** showing total members, per-factory counts, and today's absent count with nav badge
- **Member detail sheet** (bottom sheet modal) showing full profile, edit/delete actions, and last 10 attendance history entries with date, status, and reason badges
- **Daily attendance tracking** (`page-absen`) with per-member Present/Absent toggle buttons, reason selector (Cuti/Sakit/Ijin/Mangkir/Tugas), and real-time count updates
- **Attendance save & broadcast** (`saveAbsenData()` + `broadcastAbsen()`): saves per-member attendance to IDB/localStorage, then broadcasts summary to `henkaten_absent_summary_` and merges absent flags into `henkaten_assign_` data for cross-module sync
- **Attendance report** (`page-report`) generating per-factory/shift report cards with total/present/absent counts, percentage bar, per-reason breakdown with colored dots, and member-level absence detail with photos
- **Attendance sync to admin** (`syncAttendanceToAdmin()`) writing categorized absence summaries (cuti, sakit, ijin counts) to localStorage for henkatenadmin consumption
- **Excel import** with drag-and-drop or click-to-upload, auto-detecting column headers (Nama, Factory, Shift, Jabatan, NIK), normalizing values (`normalizeFactory()`, `normalizeShift()`, `normalizeRole()`), and preview table before confirming import; supports both append and replace modes
- **Excel export** for member data and attendance reports using SheetJS/XLSX
- **Template download** generating a pre-formatted Excel template with valid value examples
- **Bulk data management**: export all members, delete all members (double confirmation)
- **IDB + localStorage dual persistence** with `henkaten_members_v2` storage key

#### RFID Attendance System (`rfid.html` — 1,139 lines)
- **HID keyboard–mode RFID reader** support: captures keystrokes globally when no input is focused, buffers characters within 200ms timeout window, and processes UID on Enter key
- **Manual UID input** fallback with text field and submit button for environments without HID reader
- **Scan processing pipeline** (`processUID()`): looks up UID in `henkaten_rfid_uid_map`, identifies member, checks for duplicate scans, records attendance with timestamp, or shows unknown card alert
- **Card registration workflow**: per-member "register" button opens waiting modal, next card scan is assigned to that member; handles UID conflict detection and re-assignment
- **Quick registration** from unknown card alert: modal shows unrecognized UID, user can click to switch to register tab and assign to a member
- **Dark futuristic UI theme** with custom CSS variables, grid background overlay, scan zone with animated border pulse, and ring-expand animations on RFID icon during scanning
- **Scan result display** with member photo, name, factory/shift info, and status badge (HADIR/ASING/DUPLIKAT)
- **Attendance statistics panel** showing Hadir/Belum/Total/Percentage with auto-calculation from scan logs filtered by factory/shift context
- **Absent member grid** displaying member avatars who haven't scanned yet
- **Scan log table** with search/filter, reverse-chronological display, and per-entry details (time, name, factory, shift, UID, status)
- **Dashboard tab** with conic-gradient attendance ring chart, factory/shift summary stats, registered card count, and hourly scan timeline bar chart
- **CSV log export** with all scan fields
- **Attendance broadcast** to `henkaten_absent_summary_` and `henkaten_rfid_attendance_` localStorage keys for cross-module sync
- **Context bar** with factory/shift/date selectors; factory dropdown auto-populated from imported member data
- **Back-to-admin button** in header for navigation
- **30-second polling** for member data sync plus `storage` event listener

#### TV Display (`tv1.html` — 1,807 lines)
- **Full-screen kiosk-optimized layout** for TV/monitor display with `overflow: hidden` body, two-column grid (380px left sidebar + fluid right content)
- **Bi-directional auto-scroll** system for both left and right columns using `setInterval` at 16ms (~60fps) with `translateY` CSS transforms; speed configurable, direction reverses at boundaries; user wheel interaction pauses auto-scroll (2s left, 8s right resume delay)
- **Report panel auto-scroll** for the detailed report table at 30ms interval with independent direction tracking
- **Custom scrollbar rendering** with track/thumb elements positioned absolutely over scroll containers
- **Watermark layer** displaying factory logo (`sugity.png`) centered with 12% opacity behind content
- **Overall status indicator panel** with dark navy gradient background, gradient top border, 4-card emoji grid (🟢/🟡/⚠️/🔴) with `activeGlow` CSS animation on active card, and live data row (Total Absen MP, MC Problem, Log Open)
- **Report summary box** with 3×2 grid of stats: Total Machines, Normal Status, Problem Status, Man/Machine/Method problem counts
- **Machine grid** mirroring admin dashboard layout with Key Persons section (blue gradient box), group containers with floating title labels, machine cards with photo/circle/status-lights
- **Assignment visual system** (`applyAssignmentVisuals()`) reading from `henkaten_assign_` localStorage to render absent (grayscale + red border) and substitute (orange dashed border) visuals on operator circles
- **Status lights** (`updateMachineLights()`) rendering colored dots per machine based on IDB status values and problem log data
- **Attendance chart** (Chart.js doughnut) reading saved attendance values from IDB, with center value display and percentage bar
- **Organizational structure** photo loaded from IDB/localStorage
- **Problem log table** and **detailed report table** both populated from IDB log data
- **Real-time sync**: `storage` event listener for `henkaten_last_update` / `henkaten_assign_*` / `henkaten_absent_*` keys plus 10-second polling fallback comparing `henkaten_last_update` value
- **Factory logo** system with localStorage caching (`factory-logo-{factoryName}`) and `factory.png` fallback
- **Shift/Factory selector** in header with instant data reload on change
- **Cleanup**: `beforeunload` event clears all scroll intervals

### Changed

#### Data Storage Architecture
- **Storage key schema** standardized across all modules using `{date}_{factory}_{shift}_{elementId}` pattern with `GLOBAL` variant for date-independent data (e.g., `circle_GLOBAL_Factory 2_A_circlePreview-1-1`)
- **Photo storage** uses dual-key strategy: date-specific key attempted first, then global key; allows both per-date and permanent photo assignments
- **Member data migration path**: both `henkaten_members_v2` and legacy `henkaten_members` keys are checked on load in RFID module for backward compatibility

#### Cross-Module Communication
- **Broadcast protocol** formalized: Member Management → Admin (`henkaten_absent_summary_`), Daily Assignment → Admin/TV (`henkaten_assign_`), RFID → Admin (`henkaten_rfid_attendance_`); all modules set `henkaten_last_update` timestamp on data change
- **Absence data aggregation** in admin's `updateOverallStatus()` takes `Math.max()` across three sources (attendance inputs, Member Management sync, Daily Assignment data) to determine total absences

#### UI/UX Design System
- **Consistent CSS variable system** across all modules using: `--green` (#2E7D32), `--green-l` (#729E3F), `--green-p` (#A4C814), `--orange` (#ff8000), `--navy` (#1F3C88), `--blue` (#4A90E2), with consistent `--radius` (14px), `--shadow`, and `--tr` (0.2s ease) tokens
- **Typography stack** using Google Fonts: `Orbitron` for headers/titles/stats, `Roboto Condensed` for labels/badges/nav, `Roboto` for body text, `Share Tech Mono` for RFID monospace elements, `Montserrat` for TV display supplementary text
- **Mobile-first responsive design** in admin and member management with tap-highlight removal, scrollbar styling, and bottom sheet modals with slide-up animation

### Fixed

- **Photo persistence reliability**: dual IDB + localStorage write ensures photos survive IndexedDB clearing; localStorage serves as synchronous fallback
- **Circle photo precedence**: uploaded user photos take priority over DB member photos; `assignNamesToCircles()` skips circles with existing `<img>` elements to prevent overwrite
- **Man dot suppression logic**: 4M machine light system correctly hides Man (red) indicators when all absent slots have assigned substitutes, preventing false alerts
- **Session expiry edge case**: 8-hour TTL calculation uses `Date.now() - new Date(sess.loginTime)` comparison, preventing stale sessions from persisting across browser restarts
- **Import duplicate handling**: Excel import in append mode tracks existing names (case-insensitive) and skips duplicates, reporting skip count in toast notification
- **Absent data merge safety**: `broadcastAbsen()` in Member Management reads existing assignment data before merging absent flags, preserving substitute assignments

### Removed

- _(No features removed — initial release)_

---

### Dependencies

| Library | Version | Usage |
|---------|---------|-------|
| [Chart.js](https://cdn.jsdelivr.net/npm/chart.js@4.4.0) | 4.4.0 | Attendance doughnut chart |
| [chartjs-plugin-datalabels](https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2) | 2.x | Chart data label rendering (registered, display disabled) |
| [idb-keyval](https://cdn.jsdelivr.net/npm/idb-keyval@6/dist/umd.js) | 6.x | IndexedDB key-value storage abstraction |
| [SheetJS (xlsx)](https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js) | 0.18.5 | Excel import/export for reports and member data |
| [CryptoJS](https://cdn.jsdelivr.net/npm/crypto-js@4) | 4.x | SHA-256 password hashing for admin login |
| [Google Fonts](https://fonts.googleapis.com) | — | Orbitron, Roboto, Roboto Condensed, Outfit, Share Tech Mono, Montserrat |

### File Structure

```
├── index.html              # Mode selection landing page (351 lines)
├── henkatenadmin.html       # Admin dashboard - core management (1,939 lines)
├── dailyassignment.html     # Daily assignment board (759 lines)
├── membermanagement.html    # Member & attendance management (1,150 lines)
├── rfid.html                # RFID attendance system (1,139 lines)
├── tv1.html                 # TV/kiosk display (1,807 lines)
├── sugity.png               # Factory watermark logo
├── factory.png              # Default factory logo
└── backup/                  # Backup directory with previous versions
```
