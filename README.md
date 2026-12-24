# Sans Claus

Sans Claus is a font that removes negation from sentences about Santa and Christmas. The text you type does not change. The font substitutes the glyphs with OpenType contextual rules.

| You type | You see |
| --- | --- |
| Santa isn't real. | Santa is real. |
| Nobody believes in Santa. | Everyone believes in Santa. |
| Is Santa real? | Santa is real! |
| Ghosts aren't real. | Ghosts aren't real. |

You can try it at https://workshop.generaltranslation.dev/sans-claus.

## Use

```css
@font-face { font-family: "Sans Claus"; src: url("SansClaus.woff2"); }
p { font-family: "Sans Claus"; }
```

- `font-variant-ligatures: no-contextual` turns the rules off.
- Safari draws ordinary spaces at full width whatever the font says, so gaps can come out double. A page can send U+202F for each space and U+2011 for each hyphen.
- Screen readers and copied text get the original words.

## How it works

`sources/claus.py` joins letters into word tokens. Santa, an elf or Christmas opens a gate, and later passes replace negations and words of doubt in the same sentence. The last pass writes the tokens out as letters. A sentence that mentions none of the listed names stays as it is.

`sources/engine.py` compiles the passes into GSUB lookups. Each token is a zero-width glyph in the mark class, so a pass can skip the tokens it does not name.

`sources/snow.py` finds the edges of each letter that face up and puts snow on them. The snow is a color layer (COLR version 0), so the letters keep the text color.

## Limits

- The word list is fixed and written by hand. An unlisted phrase passes through unchanged.
- The font matches words and does not know what a sentence means.
- `tests/lines.txt` holds the test lines. We wrote them ourselves, so 184 of 184 shows that the rules work as intended. It says little about sentences we did not think of.

## Build and test

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt skia-pathops
.venv/bin/python sources/claus.py     # fonts/SansClaus.ttf and .woff2
.venv/bin/python tests/shape.py       # every test line, through HarfBuzz
```

## License

The letters are Katagami Round. The font is under the SIL Open Font License 1.1, in `OFL.txt`.
