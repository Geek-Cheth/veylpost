# Third-party software

The [GPL-3.0-only license](LICENSE) covers Veylpost’s own work. Third-party copyright holders retain their rights. Their software remains under the original terms. The repository distributes prototype source, a lockfile and selected upstream notices. It does not bundle release binaries, vendored dependency sources or fonts.

| Component | Terms used in the spike | Attribution and source |
|---|---|---|
| Slint 1.19.1 and its Slint internals | GPL-3.0-only, one of the alternatives offered by upstream | Copyright © SixtyFPS GmbH and contributors. [Upstream terms](https://slint.dev/faqs) and [package](https://crates.io/crates/slint/1.19.1). The separate royalty-free and commercial terms are not used. |
| Iced 0.14.0 | MIT | Héctor Ramón and Iced contributors. [Notice](docs/notices/iced.txt). |
| Tiny Skia 0.11.4 and 0.12.0 | BSD-3-Clause | Google Inc. and Yevhenii Reizner. [Notice](docs/notices/tiny-skia.txt). |
| fltk and fltk-sys 1.5.24 | MIT | The fltk-rs Authors. [Notice](docs/notices/fltk-rs.txt). |
| cfltk | MIT | Mohammed Alyousef. [Notice](docs/notices/cfltk.txt). |
| FLTK 1.4.5 | GNU Library GPL with FLTK exceptions | [Full terms](docs/notices/FLTK.txt). The static linking exception permits the application link. Changes to the library itself carry separate obligations. |
| Bundled libdecor in FLTK | MIT | [Notice](docs/notices/libdecor.txt). |
| DejaVu Sans | System font | [Font terms](https://dejavu-fonts.github.io/License.html). Install locally. |

## Compatibility review

The [Linux inventory](docs/linux-licenses.txt) records the actual normal and build graphs for all three spikes, including build tools. The reviewed choices allow a GPLv3 application. For alternatives, use Slint’s GPLv3 route, Apache-2.0 for self_cell, and a compatible permissive route where offered. Honor both sides of combined expressions, including MIT and Apache-2.0 for dpi and the additional Unicode terms for unicode-ident. Preserve applicable copyright, permission, patent, disclaimer and NOTICE text. The inventory records alternatives as declared by each author. Older slash-separated declarations express a choice.

Before shipping any binary, repeat the review for its exact target, features and native libraries. Assemble applicable upstream notices, license texts, corresponding source and build instructions for that artifact. Check bundled resources and changes to upstream code separately. The inventory alone is insufficient for binary distribution. See the [GNU GPL](https://www.gnu.org/licenses/gpl-3.0.html), [GNU license list](https://www.gnu.org/licenses/license-list.html) and [FLTK exceptions](https://www.fltk.org/COPYING.php).
