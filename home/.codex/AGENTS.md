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

Base all new and changed tests on the final behavior relative to the target
branch. Delete tests specific to abandoned, unshipped approaches without adding
tests to assert their absence. Preserve existing coverage for behavior that still
applies. If a case differs only in input or setup, adapt an existing test or add
a case if both inputs matter.
