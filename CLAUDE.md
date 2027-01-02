# Working on RSS Feeds

Kyle wants to ask for a change, from his phone or his PC, and have it go live without extra steps (2027-01-02).

- **A request for a change covers all of it:** make it, test it, commit it, merge it into `main` and push. Pushing alone does not update the live page: the build does. It runs every hour by itself, or right away as below. Don't stop at a branch, and don't ask him to merge, push or run a command.
- **Start the build after pushing:** `gh api -X POST repos/kyeill/rss-feeds/actions/workflows/build.yml/dispatches -f ref=main`. It works from a cloud session too. Then see how it ended with `gh api "repos/kyeill/rss-feeds/actions/runs?per_page=3"`.
- **Test before pushing to `main`:** `python3 build.py` needs sites a cloud session may not reach. If it can't run, say so and watch the GitHub build: one that fails leaves the live page as it was. Don't commit what a local build wrote to `docs/` or `cache/` unless the change needs it. If something fails, fix it or tell him; don't push it.
- **The hourly build and other sessions push here too.** Fetch first, merge what is new and keep it. Never force-push `main`.
- **Only from his PC:** the Google scripts in `apps-script/` and `refresh-script/`, which ship with `clasp`. Say so when a change needs it.
- **Do ask first** when he only asked a question or for options or a mockup, when two changes contradict each other, or before anything that would lose saved data.
- Afterward, tell him in plain words what changed, and whether the run on GitHub passed if you can see it.

Read `README.md` before changing anything, and keep it up to date.
