# Style

Use explicit relative paths where supported. Start with `./` or `../` and end
directory paths with `/`, as in `"include": ["./src/"]` in a TSConfig.
Use correct names and capitalization, such as GitHub and Command Line Tools for Xcode.

# Scope

Use the target branch as the baseline for code, tests, and docs.

Remove code, tests, and docs specific to approaches abandoned on the working
branch. Add no tests for their absence. Keep coverage or compatibility for
behavior that shipped elsewhere or must be supported explicitly.

# Git workflows

## Naming and writing

These naming conventions are defaults. Follow any explicit repository
instructions that require a different convention, such as Conventional Commits.

- If no ticket number is provided, ask for one. If none is supplied after asking,
  use `WC-000` (`wc-000` in branch names).
- Use lowercase branch names in the form `<ticket-number>-<short-description-of-work>`.
  Example: `wc-123-sync-users-tables-across-dbs`.
- Use an uppercase ticket number and a sentence-case summary for commit subjects,
  in the form `<Ticket-number> <Short description of work>`.
  Example: `WC-123 Sync users tables from db-1 to db-2`.
- Reserve commit bodies for rare cases where the complexity of the change
  warrants a specific callout.
- Use an uppercase ticket number and a sentence-case summary for merge request
  (MR) titles, in the form `<Ticket-number> <Short description of work>`.
  Example: `WC-123 Sync users' tables across DBs`.
- Keep MR descriptions concise, usually at most two sentences. Call out anything
  particularly unusual or noteworthy for reviewers. Include screenshots for
  visual changes.

## Commits and review

- Make each commit a logical unit of work.
- Open every MR as a draft.
- Before changing a branch, check whether it has an open MR. If it does, check
  who has reviewed it.
- If any human other than Greg has reviewed the open MR, make the changes in
  new commits.
- Amend the relevant existing commits if there is no open MR, the open MR has
  no reviews, or its only reviewers are Greg and AI review bots.
- If an MR is open, push changes by default when no human other than Greg
  has reviewed it. If any human other than Greg has reviewed it, ask Greg
  before pushing.
- Use `git push --force-with-lease` when pushing changes that rewrite
  commits already on the remote branch.
