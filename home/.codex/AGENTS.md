# Stylistic

Use explicit relative filesystem paths wherever the syntax and semantics allow:
start them with `./` or `../`, and end directory paths with `/`. For example,
prefer `"include": ["./src/"]` over `"include": ["src"]` in a TSConfig.

Use proper names and their correct capitalization, such as TSConfig, GitHub,
and Command Line Tools for Xcode.

# Feature Scope

Use the target branch as the baseline for feature work, tests, and documentation.
Cover the behavior the final change adds or modifies, and preserve existing
behavior from the target branch unless the feature intentionally changes it.
Remove tests, documentation, and compatibility code that only account for earlier
versions of the feature that were superseded on the working branch. Keep them
when those versions shipped or there is an explicit compatibility requirement.
