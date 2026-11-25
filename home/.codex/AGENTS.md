# Style

Use explicit relative paths where supported. Start with `./` or `../` and end
directory paths with `/`, as in `"include": ["./src/"]` in a TSConfig.
Use correct names and capitalization, such as GitHub and Command Line Tools for Xcode.

# Scope

Use the target branch as the baseline for code, tests, and docs. Limit changes
to the behavior the feature is meant to change.

Remove code, tests, and docs specific to approaches abandoned on the working
branch. Add no tests for their absence. Keep coverage or compatibility for
behavior that shipped elsewhere or must be supported explicitly.

# Tests

Test the final behavior. If a case differs only in input or setup, adapt an
existing test or add a case if both inputs matter.
