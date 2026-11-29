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
- **sample purchases**: the built-in sample receipts were removed for privacy (29 Nov 2026). If purchases tagged `smp:true` are still in the data, Settings shows a "Remove sample purchases" card (`rmSamples()`).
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
- **files**: `saveFile()` uses Chrome's save picker on Mac, the share sheet on iPhone, and a download otherwise. `zip()` writes uncompressed zips. `unzipFind()` reads one photo back out of such a zip.
- **backup and merge**: a `.ledger` file is `LEDGERBK1` + salt(16) + iv(12) + AES-GCM(PBKDF2 of a backup passphrase) of [4-byte JSON length][JSON {tx,rec,cats,alias,del}][photo bytes]. `mergeIn()`: a purchase is added if its id is new, replaced only if its `u` (last-changed time) is newer, and removed if `D.del[id]` (delete marker) is newer than its `u`. Recurring rules merge by id and keep the later `next`. Categories and remembered items are combined. Photos are added only if they're missing. `imgGC()` deletes photos no purchase uses. Recurring purchases get the id `ruleId-date`, so two devices don't create duplicates.
- **backup reminders**: `D.bk={at,every,start}` is per device and is not merged. `bkCard()` appears at the top of Purchases when `every` days have passed and there are changes. "Later" hides it until the app is reopened.
- **receipt archive**: moves photos of purchases before a chosen date off the device. Each purchase keeps `th` (a ~140 px JPEG data URL) and `arc={f:'YYYY/date store total id.jpg', z?:zipName, on}`. In Chrome (`showDirectoryPicker`) the photos are written straight into a folder on the USB drive, each write is checked, and the folder handle is saved in IndexedDB key `_dir`. In Safari and on iPhone it makes a zip, saves it via the share sheet, and removes the photos only after the user confirms the file is on the drive. To open an archived receipt: Chrome reads it from the saved folder. Otherwise the user picks the photo or the zip.
- **duplicates and matching**: `dupPairs()` treats purchases with the same date and the same total (to the cent) as possible duplicates, unless the pair is in `D.nodup` (which is synced). `dupCard()` on Purchases opens `dupShow()` (Merge / Not a duplicate / Skip). `combine(a,b)` keeps `a.id`. The richer purchase is the base, items come from whichever has more priced items, blanks are filled from the other, notes are joined, and a photo or archive is kept. The removed one gets a `D.del` marker. When a new scan has the same total within ±2 days of an existing purchase, `findMatch()` sets `E.match` and the form shows "Add to that purchase" (`attachMatch()`).
- **spreadsheet import**: `readXlsx()` unzips with `DecompressionStream('deflate-raw')` and reads shared strings, cells and notes (`xl/comments*.xml`) with no library. `sheetPlan()` turns each row into a purchase (`src:'sheet'`, `sk:'date|cents'`). The note lines become items, plus an "Other items" line if they don't add up to B−D, so the total always equals B. `taxFixed` is set from D. Categories are matched ignoring case, and new ones are added. `D.sheet{key:count}` remembers rows already imported (synced as the max of both sides), so importing again only adds new rows. Rows that look like purchases already in the app are imported and then sent to duplicate review. Note format (from the cleaned sheet): `Name [xN] $price [(fees $x)] [(saved $x)] [#Main > Sub]`, sections `Mom:`/`Dad:`/`Family:`/`Me:`, gas `41.857L @ $1.099/L`, and lines starting Paid:/Tax:/To check: are kept as notes. Column G = paid with. Transfers rows keep the whole note as text. The import screen can replace everything imported from a sheet before (`src:'sheet'`). Identical rows on the same day in the sheet are marked `nodup`. When merging, the sheet's category wins.
- **categories**: two levels written as `Main > Sub` in one string (`MAIN()`, `SUB()`, `shortCat()`). Main `Transfers` (Reimbursement, Refund, Credit card payment) is not spending (`isX()`); Spending Breakdown leaves it out and shows credit card payments separately. Main `Adult` (Cannabis, Nicotine, Alcohol, Adult content) is hidden by **Mormon Mode** (`D.mm`, per device, Settings): adult purchases disappear from the list, categories and items bought, but totals still include them.
- **money owed (Mom, Dad, Family)**: items carry `who` ('Mom'|'Dad'|'Family'; missing = the owner). `oweOf(t)` = their items' value incl. tax with discounts spread. A purchase with `by:'Mom'` (paid by Mom) makes the owner owe her for their items. Payments are purchases in `Transfers > Reimbursement` with merchant = the person; negative = they paid the owner. `oweSum()` counts from `D.oweFrom` (default 2026-01-01). Spending Breakdown has the "Money owed to you" card → `view='owe'` (`oweH`, `payM` to record a payment). The form has For / Paid by selects and a Paid with field (`t.pay`). Items can have `fee` (deposits/eco fees included in the price, shown in details and totals).
- **settings**: Mormon Mode, backup and sync, receipt archive, receipt scanning options, remembered items, sample purchases (only if any are left), categories, erase all data. There is no tax setting; the default is always 5% GST (`D.rate=5`, `D.tn='GST'` forced on load).

## Data model (in `D`)
`{cats[], rate, tn, tx[], rec[], alias{}, autocrop, del{id:time}, nodup{'idA|idB':1}, sheet{'date|cents':n}, bk{at,every,start}}`. A purchase in `tx` is `{id, date, time, merchant, items[{name, raw, code, qty, amt, cat, taxed, saved, reg}], mode, rate, oth, taxFixed, manual, note, saved, fuel{l,ppl,grade}, img, ocr, rec, smp, u, th, arc}`. Every change to a purchase must set `u=Date.now()`, and every delete must set `D.del[id]=Date.now()`, or sync breaks.

## Still to do
1. **Final phase: done and tested by the owner (28 Nov 2026).** Duplicate merge and scan-to-existing matching were added after that.
1b. **Spreadsheet import: rebuilt for the cleaned sheet (29 Nov 2026), waiting for the owner to test it.** The cleanup was done in a cloud session from the owner's upload and returned to them; it is not in the repo. The owner keeps a Google Sheet with one tab per year, named with the year. Columns: A date as text (month name + day, the year comes from the tab name), B total paid including tax, C category with the items in the cell's *note* (one "Name $price" per line, pre-tax), D tax ($ amount, "No tax" or blank), E store, F amount saved (e.g. an employee discount; goes to `saved`). The owner exports it as .xlsx and opens it in Settings. The repo is public: never commit the owner's receipts, spreadsheet, screenshots of it, or real rows from it (not even in notes or commit messages).
2. **Before going live:** turn on `LOCK`, encrypt IndexedDB images with the same key (backups are already encrypted, photos included), and maybe ask for persistent storage again.
3. **After that:** the owner wants Ledger to become a full budgeting app holding all their finances: budgets and month-to-month comparison; a CIBC credit card account updated by hand (purchases with `pay:'CIBC'` vs credit card payments, to spot interest); and a stock investment tracker (holdings, every buy lot with shares and price, gain per lot and per stock, charts and clear tables). Then the design changes.

## Testing workflow
- The owner tests on their iPhone and MacBook after each GitHub update and reports with screenshots, plus the **Scanned text** (purchase view → Scanned text → Copy text) when a receipt reads wrong.
- In a sandbox: serve the folder with `python3 -m http.server`, drive it with Playwright (Chromium is preinstalled), and use the `tesseract` CLI on flattened images to approximate the in-browser OCR.
- Parser regression check: there are no receipt samples in the repo any more, because it's public and they were the owner's real receipts. Test the parser with made-up receipt text, or ask the owner for Scanned text, and never commit real receipts.
