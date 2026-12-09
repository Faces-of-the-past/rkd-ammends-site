# Search assignments

Static page listing the search prompts assigned to each student, with suggested deadlines,
done status and a **Copy prompt** button. Published with GitHub Pages.

## Updating the page

1. Edit `data/assignments.csv` (the source of truth): one row per batch, with the columns
   *Student*, *Batch*, *Done*, *Suggested deadline* and *Search prompt*.
   Mark a batch as done with an `x` in *Done*; deadlines are `YYYY-MM-DD`.
   Tabs follow the order in which students first appear.
2. Commit and push. The GitHub Actions workflow (`.github/workflows/pages.yml`) regenerates
   the page and publishes it.

## Previewing locally

```bash
python make_page.py   # data/assignments.csv -> index.html
```

Only the Python standard library is needed (`poetry run python make_page.py` works too).

`make_page.py --help` shows how to use another input or output path.
Generated HTML is git-ignored: the published page is always built from the spreadsheet.

## Publishing (one-time setup)

In the repository settings on GitHub, under *Pages*, set *Source* to *GitHub Actions*.
The workflow can also be run by hand from the *Actions* tab.
