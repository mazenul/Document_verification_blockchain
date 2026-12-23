# Changelog

All notable changes to this project are recorded here, newest first.

## 2026-12-24: professional update

The project is easier to follow, and safer to run. The smart contract is unchanged, so an existing deployment keeps working.

### Added

- Screenshot, MIT license and `.gitignore`
- A clear message when a report generator script is missing

### Changed

- New design
- `DocumentVerification.sol` moved to `contracts/`
- `index.html`, `app.js` and `style.css` moved to `frontend/`
- Guides moved to `docs/`: `setup.md`, `quick-start.md`, `server-setup.md` and `troubleshooting.md`
- `server.py` and the file generation code in `app.js` no longer repeat themselves
- Shorter README with corrected paths

### Fixed

- The app always asked to switch to Sepolia, even when already connected to it
- File names from the blockchain are shown as plain text, so they can no longer run code in the page
- The server listens on this computer only, with debug mode off by default
- The server only serves the `frontend/` folder, not its own source code

### Removed

- `DEBUG_RELOAD_ISSUE.md` and the debug messages it described

### Still open

- `Log_file_generator/system_logger.py` and `Malware_file_generator/malware_report.py` are not in the repository, so the two generate buttons cannot work yet

---

## How to use this file

Add a new section at the top for each update, with the date and a short list under **Added**, **Changed**, **Fixed** or **Removed**.
