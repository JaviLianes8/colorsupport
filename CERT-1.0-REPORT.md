# colorsupport 1.0.0 certification report

Reviewed revision: `e5dea79df969fbf67e02cd1936e56fff86d3a43b`. Neither release archive contains this report.

## Final scorecard

| Item | Result | Evidence |
| --- | --- | --- |
| 1 | PASS | Seven public names and signatures; comparisons and a pickle round trip across the installed 0.1.0 upgrade. Behavior changes are in the changelog. |
| 2 | PASS | All seven exports resolve from `colorsupport`; public examples use that import path. |
| 3 | PASS | Ten public doctests and five README/GUIDE examples executed against the release wheel. |
| 4 | PASS | Strict mypy passed for the source and tests; `py.typed` is in the wheel. |
| 5 | PASS | Bounded API diagnostics and fixed CLI usage errors do not repeat rejected values or custom type labels. |
| 6 | PASS | Contracts cover public names, numeric and stream boundaries, precedence, terminfo, Windows modes and the installed command. |
| 7 | PASS | Eleven primary references; 3,000 vectors against the pinned Node implementation; native Windows console and 41 Ubuntu terminfo entries. |
| 8 | PASS | Clean wheel install and actual PyPI 0.1.0 upgrade passed on Windows 3.13.17 and 3.14.2 and Ubuntu 3.14.4. Both CLI launchers exercised. |
| 9 | PASS | Seeded environment, numeric and binary inputs, bounded diagnostics, malformed terminfo and real closed output streams. |
| 10 | PASS | Eight native Windows source suites and Ubuntu 3.14.4. The table records the separate installed cases and the reason for each skip. |
| 11 | PASS | Both native release archives passed strict Twine. README and GUIDE describe the comparison domains and exceptions. |
| 12 | PASS | Dated 1.0.0 changelog records deliberate changes from 0.1.0. |
| 13 | PASS | Version 1.0.0, Production/Stable, Python 3.10 through 3.14, MIT metadata, project links and no runtime dependencies. |
| 14 | PASS | 16 wheel RECORD entries, 11 verified source blobs and 57 regular sdist files, including 56 exact tracked members. License and typing marker included. |
| 15 | PASS | Format, lint, strict mypy and pytest passed independently. |
| 16 | PASS | The independent reviewer audited eleven test reports, the exact archives, 19 mutations, equivalent Node harnesses and the five final verdicts. No open findings. |
| 17 | Ready | Release branch `release/1.0.0`; merge and registry verification are recorded separately. |
| 18 | PASS | 19 individual mutations failed their contract checks and the source was restored. |
| 19 | PASS | Five independent lenses converged on the reviewed revision; their evidence is below. |

## Interpreter results

| Platform and CPython | Passed | Skipped | Time | Clean wheel install and 0.1.0 upgrade |
| --- | ---: | ---: | ---: | --- |
| Windows 3.10.19 (uv) | 2,361 | 3 | 13.31 s | Not run on this interpreter |
| Windows 3.11.9 | 2,363 | 3 | 12.12 s | Not run on this interpreter |
| Windows 3.11.11 (Blender) | 2,363 | 3 | 13.43 s | Not run on this interpreter |
| Windows 3.12.12 (uv) | 2,363 | 3 | 12.17 s | Not run on this interpreter |
| Windows 3.13.2 | 2,365 | 3 | 13.21 s | Not run on this interpreter |
| Windows 3.13.17 | 2,365 | 3 | 12.96 s | Both passed separately (26.91 s) |
| Windows 3.14.2 (uv) | 2,365 | 3 | 12.78 s | Both passed separately (29.30 s) |
| Windows 3.14.2t (GIL disabled) | 2,365 | 3 | 18.31 s | Not run on this interpreter |
| Ubuntu 3.14.4 (WSL) | 2,365 | 2 | 44.59 s | Both passed within the suite |

The matrix ran the source suite on every supported version found locally. Native Windows source runs skipped the POSIX FIFO test and the two opt-in install cases; the latter ran separately on 3.13.17 and 3.14.2. Ubuntu ran both install cases and skipped two Windows console tests. The set of collected parametrizations varies by Python version.

The inventory checked PATH, the launcher, registry, uv, Blender, WSL and standard installation directories. Python 3.8.20 and 3.9.25 are below the minimum. The old 3.13.11t registry target is absent; the stale 3.10.19, 3.12.12 and 3.14.2t registrations had runnable uv equivalents recorded above. The historical 3.10.11, 3.10.22, 3.11.18, 3.12.10, 3.12.16, 3.13.18, 3.14.6, 3.14.10 and 3.14.10t builds were not found in the current inventory and are not claimed for this revision.

## Distribution and upgrade

The baseline wheel downloaded from public PyPI (0.1.0) had SHA-256 `9c0a1f71544cde45f7a181695f36a209009fa918a3e4ea99f5766e6c150c7d37`. The audited 1.0.0 wheel had SHA-256 `248b40bb003f1e016e3930ee7bfc42581c2985da9d32b0c4e3fd9c8bccb08e2b` and the sdist `fb1e4b2a9a067f2d6f647acd3cffb865f8a9647e9cccc7cb2be7cdaf0c1cbc5a`. The wheel matches the preceding reviewed build byte for byte. Its sdist differs from that build only in `tests/test_reference.py`, which provides the same reference input through a regular file. Both Node harnesses returned byte-identical results for all 3,000 seeded vectors.

## Independent QA

| Lens | Result | Evidence |
| --- | --- | --- |
| A: API and docs | PASS | Seven exports and signatures remain compatible; ten doctests, five examples and four version boundaries on the exact wheel. Actual 0.1.0 upgrade and tested pickle. |
| B: Correctness and references | PASS | All 3,000 reference vectors on native Node 24.18.0 on Windows and Node 22.23.1 in Ubuntu. Windows console, 41 ncurses results and eleven primary pins independently checked. |
| C: Robustness | PASS | 2,500 numeric and 800 malformed terminfo probes, twelve platform and 27 stream controls; eightfold input grew about 4.5-fold in the final Windows run. Ubuntu closed stderr and FIFO checks passed. |
| D: Packaging and end to end | PASS | Verified both archives, eight native Windows source suites, the Ubuntu suite and the separate installed-wheel tests on Windows 3.13.17 and 3.14.2. |
| E: Contract strength | PASS | Independent run detected all 15 mutations, with original hashes restored. The final harness change does not touch source, configuration or any of the seven selected contract files; the wheel is byte-identical. |

## Mutation evidence

Python 3.13.2 on Windows. One source change was loaded at a time; the checkout
was not changed. All 19 mutations below produced a test failure. R16 checks the
current redaction contract, replacing the former length-only check.

| Mutation | Test that failed |
| --- | --- |
| R02: Trust __class__ via isinstance | `test_boundary_values.py::test_when_of_another_type_is_unknown` |
| R14: Accept negative imaginary parts | `test_operand_domain.py` |
| R16: Print caller-controlled class names | `test_boundary_values.py::test_parse_type_error_does_not_name_user_classes` |
| R26: Use auto for non-text when | `test_boundary_values.py::test_when_of_another_type_is_unknown` |
| R54: Strip Detection reason | `test_boundary_values.py::test_detection_text_keeps_the_reason_verbatim` |
| M01: Guess that an unrecognized TeamCity version is older | `test_ci.py::test_teamcity_unrecognized_version_uses_a_fixed_reason` |
| M02: Accept TeamCity 9.1 without the second dot | `test_ci.py::test_teamcity_version_pattern` |
| M03: Guess that iTerm2 is older when its version is absent | `test_terminal.py::test_iterm_without_a_version_reports_256_without_guessing_its_age` |
| M04: Search digits anywhere in iTerm2 version | `test_terminal.py::test_iterm_version_decides_its_depth` |
| M05: Discard existing Windows mode flags | `test_windows_oracle.py::test_enable_vt_matches_the_mode_oracle` |
| M06: Reject a 32768-byte terminfo entry | `test_terminfo_contract.py::test_entry_size_limit_is_inclusive` |
| M07: Treat zero terminfo colors as absent | `test_terminfo_contract.py::test_zero_colors_is_distinct_from_missing` |
| M08: Suppress all write errors | `test_cli.py::test_stdout_failure_code` |
| M09: Drop stdout flush | `test_cli.py::test_stdout_failure_code` |
| M10: Turn closed stdout into an output failure | `test_cli.py::test_closed_stdout_keeps_success` |
| M11: Misclassify EPIPE as a write failure | `test_cli.py::test_stdout_failure_code` |
| M12: Treat any Windows EINVAL as a lost reader | `test_cli.py::test_stdout_failure_code` |
| M13: Use the enum ordinal as the JSON color count | `test_cli.py::test_json_output` |
| M14: Make --check strictly greater than the minimum | `test_cli.py::test_check_is_an_exit_code` |
