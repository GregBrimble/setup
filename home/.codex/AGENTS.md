# Style

Use explicit relative paths where supported. Start with `./` or `../` and end
directory paths with `/`, as in `"include": ["./src/"]` in a TSConfig.
Use correct names and capitalization, such as GitHub and Command Line Tools for Xcode.

# Scope

Use the target branch as the baseline for code, tests, and docs. Cover the final
behavior and preserve existing behavior unless the change intentionally alters it.
Remove tests, docs, and compatibility code for superseded working-branch versions.
Keep them if those versions shipped or compatibility is explicitly required.

# Tests

If a regression only changes the input or setup, adapt an existing test. Add a case
if both inputs matter. Use a separate test when it covers distinct behavior or
makes the setup and assertions clearer. Preserve coverage of distinct outcomes
and code paths.
