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

## Commits and review

- Make each commit a logical unit of work.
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
