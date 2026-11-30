# Pokédaisy Live Progress Dashboard Implementation Plan

**Goal** Give the user a live overview of the library, with exact build and
cartridge status tied to the existing release evidence.

**Architecture** A read-only Python server on loopback projects the existing
ledger, checkpoint, planner, and QA receipts into a browser view. The view polls
the server while open. The release gate remains the authority for qualification.

- [x] Build the progress model and use the existing release gate to verify
  exact receipts. Keep historical representative HD evidence separate.
- [x] Render the overall counts, filters, profile details, and work queue.
- [x] Verify the live counts against `qa_progress.py --library --compact`.
  Exercise refresh, malformed data, and a stale candidate with private fixture
  records so the real ledger is untouched.
- [x] Start the dashboard and use it to select the next asset batch.
- [ ] Continue signed CI and device preparation from the checkpoint. Verify
  backup space and restorability before installing any candidate.
