# Articles: how this section works

- Sources are Markdown files in `articles/_src/creators/` and `articles/_src/brands/`. The format is described at the top of `scripts/build-articles.py`.
- Build with `python3 scripts/build-articles.py`, then `python3 scripts/build-partials.py`.
- An article is published only when it has the line `Status: approved` under its title (added only after JT approves it) and no `[VERIFY ...]` note left. Facts about TikTok's rules, fees and menus must be confirmed by JT first. `--preview` builds everything, marked as drafts and hidden from search engines, for review only.
- Everything from `## For JT to verify` down is never published.
- Nothing is published without JT's approval.
- New article drafts arrive weekly as Google Docs in the Drive folder "Marketing Content". When JT approves one, copy its text into a new source file here, add `Date: YYYY-MM-DD` under the title, and rebuild.
