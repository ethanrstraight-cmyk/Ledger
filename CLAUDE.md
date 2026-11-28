# Ledger app — handoff for Claude Code

Personal receipt and spending tracker. Offline web app (PWA) for iPhone and MacBook, hosted free on GitHub Pages from the repository `ledger`. Built with Claude in a chat on 27 Nov 2026. This note is enough to pick up the work.

## The owner's priorities
- Cheapest possible: no subscriptions, no Apple Developer account, $0 hosting.
- Secure and private: financial data never leaves their devices. No server, no database, no cloud copy.
- Works offline once installed. No AI needed to use it.
- Automatic sync between devices would be nice but isn't required. Manual encrypted backup/merge is the agreed plan.
- They are mindful of token use: functionality first, visual redesign last.
- They are not a developer. Explain things in plain words, give step-by-step instructions, and have them test on their phone.

## Files (repository root, all served by GitHub Pages)
| File | What it is |
|---|---|
| `index.html` | The whole app: HTML, CSS and JavaScript in one file (~70 KB). |
| `sw.js` | Service worker. Network-first for the app's own files (4 s timeout, then cache), cache-first for `cdn.jsdelivr.net` (OCR engine). Bump `V` to force a cache refresh. |
| `manifest.json` | PWA manifest (name "Ledger", standalone, light theme). |
| `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` | App icons (green square, receipt shape). |

To deploy, commit to `main` and GitHub Pages republishes in 1–2 minutes. The installed app picks up a new `index.html` the next time it's opened online.

## How `index.html` is organized
One `<script>` block, in sections marked `/* ---------- name ---------- */`:
- **encryption**: AES-256-GCM + PBKDF2 passphrase lock. `LOCK=false` turns it off for testing (data is then stored in plain localStorage key `ledger_plain`). Set `LOCK=true` before real use; encrypted data goes to key `ledger_v1`. Receipt images in IndexedDB are NOT encrypted yet, so encrypting them is a to-do before going live.
- **tax maths**: `calc(t)` gives subtotal, tax, total and per-item tax. Modes: `none`, `all`, `items` (ticked items), `manual` (legacy). `t.rate` is per purchase. `t.oth=true` means a custom "Other %" rate. `t.taxFixed` holds the printed tax from a scanned receipt, so totals match the receipt to the cent. It's cleared when prices or tax mode change.
- **receipt parser**: `parseReceipt(text, rate)` turns OCR text into a purchase with merchant, date, time, items, subtotal, tax, total, savings, fuel and `flags` (the "Please check" messages). Handles:
  - Canadian GST markers (`G - GST`), GST-included fuel receipts, Costco enviro/deposit lines merged into the item above.
  - Discounts as negative items, savings ("YOU SAVED", Regular vs Our Price, Total Savings).
  - Multi-line item names, unreadable item prices (falls back to the subtotal), and common OCR misreads (`]`→`l`, comma decimals, 6/8/9 misread as 0 in dates, implausible tax).
  - `knownMerchant()` prefers store names already saved in purchases.
- **item memory**: `D.alias` maps printed text (or product code) to the name and category the user chose, e.g. "SPK" → "Sour Patch Kids". Learned on save, also editable in Settings.
- **sample receipts**: `SAMPLES` has 9 of the user's real receipts as typed text. Settings has "Load into Add form", "Add all 9 as purchases" and "Remove samples" (tagged `smp:true`). Remove before finalizing.
- **receipt images**: IndexedDB `ledger_img` stores `{buf,type}` keyed `r…`. Images are rendered from `img[data-img]` by `hydrate()`, which runs via a MutationObserver on `#app`. Call `hydrate()` manually for overlays outside `#app`.
- **photo in, auto-crop**: file input (camera or library) → `detect()` finds the receipt edges (Otsu threshold on the min RGB channel, largest bright region, extreme corners). Crop screen (`view='scan'`) has 4 draggable corners plus Rotate, Auto and Full photo. Settings toggle `D.autocrop` (turn off for a scanner, which skips the crop screen).
- **flatten**: perspective warp (`homog`), greyscale, shadow removal (divide by local mean via an integral image), contrast stretch. The result is saved as a ~1000 px wide JPEG at 0.6 quality.
- **OCR**: tesseract.js 5.1.1 from jsDelivr, loaded on first scan (needs internet once, then cached by the service worker and tesseract's own IndexedDB cache). PSM 4, `preserve_interword_spaces=1`. Settings has "Download reader for offline use".
- **navigation and views**: `view` is one of `list`, `det`, `form`, `rep`, `set`, `scan`. The bottom nav has Purchases, Spending Breakdown and Settings, plus a floating round **+** button (`#fab`) that opens the Add form. Leaving the Add form keeps a draft (`DR`).
- **Purchases list**: one continuous list, oldest to newest, with month headings. The custom month/year wheel picker (`openMP`) lists only years that have purchases plus the current year, doesn't loop, greys out future months, and applies only on ✓. Reset goes to the current month.
- **form (Add/Edit)**:
  - Photo button at top, then a "Please check" card, date, store, item rows (name + `$` price, auto-adding blank row, Enter / "Next ↵" moves on).
  - Category dropdown (single category or "Split…" with coloured chips and tick boxes) and tax dropdown (No tax, 5% GST all, 5% GST pick items, Other %…) side by side.
  - Notes and Reoccurring (monthly on a day, or every N weeks), fuel details, savings.
- **reports (Spending Breakdown)**: monthly total, tax paid, saved, fuel (litres, fill-ups, average $/L), by category, and items bought. Items bought shows the price paid per item (tax included, discounts spread over the purchase's items, discount lines hidden).
- **settings**: receipt scanning options, remembered items, receipt reader test, categories, erase all data. There is no tax setting; the default is always 5% GST (`D.rate=5`, `D.tn='GST'` forced on load).

## Data model (in `D`)
`{cats[], rate, tn, tx[], rec[], alias{}, autocrop}`. A purchase in `tx` is `{id, date, time, merchant, items[{name, raw, code, qty, amt, cat, taxed, saved, reg}], mode, rate, oth, taxFixed, manual, note, saved, fuel{l,ppl,grade}, img, ocr, rec, smp}`.

## Still to do
1. **Final phase (next):**
   - Encrypted backup file export/import with a smart merge (add new or changed purchases by id, no overwrite) to sync iPhone ↔ Mac via iCloud Drive.
   - Backup reminders.
   - Receipt archiving: move receipt images older than a chosen date into an archive. Safari on Mac can't write to a USB drive directly, so the Mac side should use Chrome's File System Access API to write to and read from a folder on the USB drive. On iPhone, Safari saves via the share sheet or Files. Keep a thumbnail and filename on each purchase, and let the user open archived receipts when the drive is plugged in.
2. **Before going live:** turn on `LOCK`, encrypt IndexedDB images with the same key, remove `SAMPLES` and the test card, and maybe ask for persistent storage again.
3. **After that:** the owner will add more features (budgets and month-to-month comparison, and a stock investment tracker with charts are in the project description), then do all the design changes.

## Testing workflow
- The owner tests on their iPhone and MacBook after each GitHub update and reports with screenshots, plus the **Scanned text** (purchase view → Scanned text → Copy text) when a receipt reads wrong.
- In a sandbox: serve the folder with `python3 -m http.server`, drive it with Playwright (Chromium is preinstalled), and use the `tesseract` CLI on flattened images to approximate the in-browser OCR.
- Parser regression check: every entry in `SAMPLES` should give the right total, tax and savings (currently 9/9 from typed text, 6/9 from real photos, with the other 3 flagged for checking).
