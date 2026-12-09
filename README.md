# Search assignments

Static page listing the search prompts assigned to each student, with suggested deadlines,
done status and a **Copy prompt** button. Published with GitHub Pages.

## Updating the page

1. Edit `data/batches-assigned.xlsx` (the source of truth): one sheet per student, with the columns
   *Batch*, *Done*, *Suggested deadline* and *Search prompt* (in any order).
2. Regenerate `index.html`:

   ```bash
   poetry install                  # once
   poetry run python make_page.py  # data/batches-assigned.xlsx -> index.html
   ```

3. Commit and push.

`make_page.py --help` shows how to use another input or output path.

## Publishing

In the repository settings on GitHub, under *Pages*, choose *Deploy from a branch*
and select the `main` branch, root folder.
