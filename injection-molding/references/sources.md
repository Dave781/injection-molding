# Optional local search

The skill works without a library. Run these commands from the skill directory.

## Build an index

Select a folder that contains only documents you want to search. Run the build command only on request.

```sh
python3 scripts/library.py build "/path/to/references"
```

You can also set `INJECTION_MOLDING_LIBRARY` and run `python3 scripts/library.py build`.
The command reads supported files in that folder and its subfolders. It skips hidden files and symbolic links.

| Format | Requirement |
|---|---|
| UTF-8 text or Markdown | Python 3.10+ with SQLite FTS5 |
| PDF with selectable text | Also install Poppler for `pdftotext` |
| DOC or DOCX | Also use macOS `textutil` |

The index contains extracted text. Keep it private. The default folder is `~/.cache/injection-molding`.
Set `INJECTION_MOLDING_CACHE` to a separate folder outside the project to isolate a different library.
Use the same cache setting for all commands. A successful build replaces only the selected index.
Rebuild after document changes. To disable search, select an empty cache folder.

## Search

```sh
python3 scripts/library.py status
python3 scripts/library.py search "knit line" --limit 2
python3 scripts/library.py read 1 3
```

Search returns a document number and a section number in brackets. Use both numbers with `read`.
For PDFs, the section number is the physical page. Other files use section 1.
Use `--phrase` to keep the original search terms in order. Results are for local review only.

## Use the results

Run `status` once before you decide that no index exists.
Read the matching section before you use it. Extracted tables and equations can be garbled.
Give the user a pointer to the passage, for example "your document 12, page 30". The user can then check it.
Summarize in your own words. Do not paste long passages.
Separate three things in the answer: what the document says, what the user measured and what you infer.
Do not describe the library in files or messages meant for other people.
