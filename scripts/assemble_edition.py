"""Assemble the complete Capital Atlas edition from the approved, camera-ready installment exports, then verify it.

Use only when the approved individual PDFs exist and no approved complete edition was supplied.

  python3 scripts/assemble_edition.py <folder-with-approved-pdfs> <output.pdf> [--titles library.json --edition 2026-12]

Expected names in the folder: I01.pdf, I01-plates.pdf, ... I08.pdf, I08-plates.pdf (all sixteen required).
The output keeps every page as-is (searchable text, link annotations) and gets a bookmark per installment, with
"Companion plates" and each source file's own bookmarks nested beneath it. Verification fails loudly if page
count, bookmarks, links or text extraction don't match the sources.
"""
import sys, os, json, argparse
from pypdf import PdfReader, PdfWriter

def outline_items(reader, items=None):
    """Flatten a source outline into (title, page_index, children)."""
    items = reader.outline if items is None else items
    out = []
    i = 0
    while i < len(items):
        it = items[i]
        if isinstance(it, list):
            i += 1
            continue
        children = items[i + 1] if i + 1 < len(items) and isinstance(items[i + 1], list) else []
        try:
            page = reader.get_destination_page_number(it)
        except Exception:
            page = None
        out.append((it.title, page, outline_items(reader, children) if children else []))
        i += 1
    return out

def add_outline(writer, entries, offset, parent):
    for title, page, children in entries:
        if page is None:
            continue
        node = writer.add_outline_item(title, page + offset, parent=parent)
        add_outline(writer, children, offset, node)

def uri_links(reader):
    n = 0
    for p in reader.pages:
        for a in p.get('/Annots') or []:
            a = a.get_object()
            if a.get('/Subtype') == '/Link' and '/A' in a and a['/A'].get('/URI'):
                n += 1
    return n

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument("--titles", default=None, help="library.json, to label bookmarks with approved titles")
    ap.add_argument("--edition", default=None, help="Capital Atlas edition id in library.json (default: the current one)")
    a = ap.parse_args()
    titles = {}
    if a.titles and os.path.exists(a.titles):
        pub = next(p for p in json.load(open(a.titles))['publications'] if p['id'] == 'capital-atlas')
        ed = next((e for e in pub['editions'] if (e['id'] == a.edition if a.edition else e.get('current'))), pub['editions'][0])
        for it in ed['items']:
            titles[it['id']] = it.get('title')

    parts = []
    for n in range(1, 9):
        iid = 'I%02d' % n
        main_pdf = os.path.join(a.src, iid + '.pdf')
        plates_pdf = os.path.join(a.src, iid + '-plates.pdf')
        for need in (main_pdf, plates_pdf):
            if not os.path.exists(need):
                sys.exit('Missing approved export: %s. Not assembling a partial edition.' % need)
        parts.append((iid, main_pdf, plates_pdf))

    w = PdfWriter()
    expected_pages = expected_links = 0
    sources_text = []
    for iid, main_pdf, plates_pdf in parts:
        label = '%s · %s' % (iid, titles.get(iid)) if titles.get(iid) else iid
        r = PdfReader(main_pdf)
        start = len(w.pages)
        w.append(r, import_outline=False)
        top = w.add_outline_item(label, start)
        add_outline(w, outline_items(r), start, top)
        expected_pages += len(r.pages)
        expected_links += uri_links(r)
        sources_text += [bool((p.extract_text() or '').strip()) for p in r.pages]
        if os.path.exists(plates_pdf):
            rp = PdfReader(plates_pdf)
            ps = len(w.pages)
            w.append(rp, import_outline=False)
            pnode = w.add_outline_item('Companion plates', ps, parent=top)
            add_outline(w, outline_items(rp), ps, pnode)
            expected_pages += len(rp.pages)
            expected_links += uri_links(rp)
            sources_text += [bool((p.extract_text() or '').strip()) for p in rp.pages]
    w.add_metadata({'/Title': 'Immune Futures Capital Atlas, December 2026 (Complete Edition)', '/Author': 'Immune Futures'})
    w.page_mode = '/UseOutlines'
    with open(a.out, 'wb') as f:
        w.write(f)

    # ---- verify
    v = PdfReader(a.out)
    problems = []
    if len(v.pages) != expected_pages:
        problems.append('page count %d != %d' % (len(v.pages), expected_pages))
    tops = [t for t in v.outline if not isinstance(t, list)]
    if len(tops) != 8:
        problems.append('expected 8 top-level bookmarks, found %d' % len(tops))
    got_links = uri_links(v)
    if got_links != expected_links:
        problems.append('source links %d != %d' % (got_links, expected_links))
    out_text = [bool((p.extract_text() or '').strip()) for p in v.pages]
    if out_text != sources_text:
        problems.append('searchable text differs from the sources on some pages')
    order = [v.get_destination_page_number(t) for t in tops]
    if order != sorted(order):
        problems.append('bookmarks out of page order')
    if problems:
        sys.exit('VERIFICATION FAILED: ' + '; '.join(problems))
    print('Assembled %s: %d pages, %d bookmarks at top level, %d source links preserved, text intact.' % (a.out, len(v.pages), len(tops), got_links))

if __name__ == '__main__':
    main()
