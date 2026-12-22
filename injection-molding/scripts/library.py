"""Build and query an optional local reference index."""
import argparse
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import unicodedata
from contextlib import closing

CACHE = Path(os.getenv('INJECTION_MOLDING_CACHE', Path.home() / '.cache/injection-molding')).expanduser().resolve()
DB = CACHE / 'references.sqlite3'
FORMATS = {'.txt', '.md', '.pdf', '.doc', '.docx'}


def extract(path):
    suffix = path.suffix.lower()
    if suffix in {'.txt', '.md'}:
        return [path.read_text(encoding='utf-8-sig')]
    pdf = suffix == '.pdf'
    cmd = (['pdftotext', '-layout', '-enc', 'UTF-8', str(path), '-'] if pdf else
           ['textutil', '-convert', 'txt', '-encoding', 'UTF-8', '-stdout', str(path)])
    result = subprocess.run(cmd, capture_output=True, timeout=120)
    if result.returncode:
        raise ValueError('Document conversion failed')
    text = result.stdout.decode('utf-8')
    return text.removesuffix('\f').split('\f') if pdf else [text]


def build(folder):
    if not folder or not folder.strip():
        raise ValueError('Select a folder or set INJECTION_MOLDING_LIBRARY.')
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise ValueError('Select an existing folder.')
    if CACHE.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError('Keep the cache outside the skill.')
    CACHE.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, scratch = tempfile.mkstemp(dir=CACHE)
    os.close(fd)
    try:
        with closing(sqlite3.connect(scratch)) as db:
            db.execute("""CREATE VIRTUAL TABLE pages USING fts5(
                doc UNINDEXED, number UNINDEXED, body, tokenize='porter unicode61')""")
            count = 0
            for directory, subdirs, filenames in os.walk(root, onerror=raise_walk_error):
                subdirs[:] = sorted(d for d in subdirs if not d.startswith('.')
                                    and not (Path(directory) / d).is_symlink())
                for name in sorted(filenames):
                    path = Path(directory) / name
                    if (name.startswith('.') or path.suffix.lower() not in FORMATS
                            or path.is_symlink() or not path.is_file()):
                        continue
                    count += 1
                    try:
                        parts = extract(path)
                    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
                        raise ValueError(f'Cannot read document {count}. Check format and converter.') from error
                    pages = [(count, i, unicodedata.normalize('NFKC', raw).strip())
                             for i, raw in enumerate(parts, 1) if raw.strip()]
                    if not pages:
                        raise ValueError(f'Document {count} contains no readable text.')
                    db.executemany('INSERT INTO pages VALUES(?,?,?)', pages)
            if not count:
                raise ValueError('No supported documents found.')
            db.commit()
            status(db)
        os.replace(scratch, DB)
    finally:
        Path(scratch).unlink(missing_ok=True)


def raise_walk_error(error):
    raise error


def status(db):
    count, pages = db.execute('SELECT count(distinct doc), count(*) FROM pages').fetchone()
    print(f'Documents: {count}. Searchable sections: {pages}.')


def search(db, args):
    wording = args.query
    if not args.phrase:
        for pattern, target in [
            (r'\bknit[ -]?lines?\b', 'weld line'),
            (r'\bsilver[ -]?streaks?\b', 'splay'),
            (r'\b(?:non[ -]?return valve|NRV)\b', 'check ring'),
            (r'\bv\s*[/→-]\s*p(?:\s+transfer)?\b', 'stage transfer'),
        ]:
            wording = re.sub(pattern, target, wording, flags=re.I)
    terms = re.findall(r'\w+', wording)
    if not terms or args.limit < 1:
        raise ValueError('Enter search terms and a positive limit.')
    query = ('"'+' '.join(terms)+'"' if args.phrase else
             ' AND '.join('"'+t+'"' for t in terms))
    rows = db.execute("""
        SELECT doc, number, snippet(pages,2,'','', ' … ', 42), body
        FROM pages WHERE pages MATCH ? ORDER BY rank, doc, number
        """, (query,))
    seen = set()
    for doc, page, snippet, body in rows:
        key = re.sub(r'\W+', '', body.casefold())
        if key in seen:
            continue
        seen.add(key)
        print(f'[{doc} {page}]', ' '.join(snippet.split()))
        if len(seen) >= args.limit:
            break
    if not seen:
        print('No matching passages.')


def run(args):
    if args.action == 'build':
        build(args.folder)
        return
    if not DB.is_file():
        if args.action == 'status':
            print('No optional index.')
            return
        raise ValueError('No optional index.')
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro', uri=True)) as db:
        if args.action == 'status':
            status(db)
        elif args.action == 'read':
            row = db.execute('SELECT body FROM pages WHERE doc=? AND number=?',
                             (args.doc, args.page)).fetchone()
            if not row:
                raise ValueError('No text at this location.')
            print(row[0])
        else:
            search(db, args)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    builder = actions.add_parser('build')
    builder.add_argument('folder', nargs='?', default=os.getenv('INJECTION_MOLDING_LIBRARY'))
    actions.add_parser('status')
    find = actions.add_parser('search')
    find.add_argument('query')
    find.add_argument('--phrase', action='store_true')
    find.add_argument('--limit', type=int, default=3)
    read = actions.add_parser('read')
    read.add_argument('doc', type=int)
    read.add_argument('page', type=int)
    try:
        run(parser.parse_args())
    except (ValueError, sqlite3.Error) as error:
        sys.exit(str(error))
    except OSError:
        sys.exit('Cannot access the selected folder or local cache.')
