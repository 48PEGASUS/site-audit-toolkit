# ECS-42: Static link integrity experiment

This synthetic experiment tests what an HTTP-status-only link checker finds on a local fixture. It does not test a client or production site, search indexing, AI visibility, traffic, or revenue.

## Reproduce

With Python 3.10+ and no external dependencies, copy this folder to a temporary location and run `python run_case.py` there. All test requests stay on loopback (127.0.0.1). The harness verifies the Git blob hash of the [exact toolkit source](https://github.com/48PEGASUS/site-audit-toolkit/blob/ed1fd9107e959762b2b573780b11dce85ec1c7c8/static_links.py) before running. It overwrites `case-results.json` in its own folder, so keep the original for comparison. Timestamps, environment information, and printed link order can differ between runs.

## Results

Three baseline runs returned HTTP 200 for 5 of 8 targets. After restoring three deliberately missing targets, three repeat runs returned HTTP 200 for all 8. The deliberately wrong-content page returned HTTP 200 throughout; the status-only checker did not flag it. The change from 62.5% to 100% measures HTTP status, not content correctness.

`case-results.json` and `run-log.txt` preserve the original run. The source URL inside those records reflects the URL recorded at the time; the pinned source is linked above.

### SHA-256 checksums

```text
9aec1fa8c6123f0e00061d715e4f3b56846b214dd4eb6208ea6a1aa2bd7c08e5  static_links.py
7bb2b07552f429d9d05b63caa3bce72b37100ff24f2d28fd7e48e426577101c8  run_case.py
e4076965007c4a6e515cc13106c1db5da4c7bf18fdda38cac0bb6baf47789731  case-results.json
f71fcaca5958213b2a7df1e513a0483940f08fb5f8bb7914e2507cd4e0fad7cd  run-log.txt
```
