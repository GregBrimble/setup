# Style

Use explicit relative paths where supported. Start with `./` or `../` and end
directory paths with `/`, as in `"include": ["./src/"]` in a TSConfig.
Use correct names and capitalization, such as GitHub and Command Line Tools for Xcode.

# Scope

Use the target branch as the baseline for code, tests, and docs. Preserve its
behavior unless the final change intentionally alters it. Remove code, tests,
and docs that exist only for an approach abandoned on the working branch,
unless it shipped elsewhere or compatibility is explicitly required.

# Tests

Choose regression tests from the final diff against the target branch. When you
remove an unshipped approach, delete tests specific to it without replacing them
with tests that assert its absence. If the final behavior is already covered,
keep that coverage. For a new regression that differs only in input or setup,
adapt an existing test or add a case if both inputs matter.
