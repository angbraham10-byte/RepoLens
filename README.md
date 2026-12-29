# RepoLens

Find documentation gaps before asking someone to make their first contribution.
RepoLens reads a local folder and gives a specific fix for each missing item.
It makes no network requests, modifies no project files and never runs the target code.

## Setup

Unzip the release and open a terminal in the RepoLens directory. Use Python 3.9 or later.
There are no dependencies to install. No account or API key is required.

## Usage

    python3 repolens.py examples/starter
    python3 repolens.py .
    python3 repolens.py /path/to/project --json --strict

The starter passes 2/7 checks (README and Uso). Try adding a section named
`## Instalación` with setup instructions and run again for 3/7.
The bundled RepoLens directory passes 7/7. JSON returns one object per check
with the evidence in found or a suggested fix in action.
Exit codes are 0 for a completed scan, 1 for gaps with --strict, and 2 for input errors.

## What counts

The scanner looks for nonblank README, CONTRIBUTING and SECURITY files in the root,
docs or .github, plus LICENSE, LICENCE or COPYING at the root. It accepts .md,
.txt, .rst or no extension. It checks the first 256 KiB per matching file.
The README needs three Markdown headings for setup, usage and testing.
English and Spanish titles are supported. See SECTIONS in repolens.py for exact matches.
Fenced examples are ignored. Nested symlinks are skipped.

These checks measure presence only. A passing result cannot establish accuracy,
license validity or whether the instructions work. Other heading styles may be missed.

## Testing

    python3 -B -m unittest -v

## License

MIT. See LICENSE.
