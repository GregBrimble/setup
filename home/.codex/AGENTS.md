# Stylistic

Qualify filesystem paths wherever the syntax and semantics allow. Start relative
paths with `./` or `../`, and end directory paths with `/`. For example, prefer
`"include": ["./src/"]` over `"include": ["src"]` in a tsconfig.
