# omarchy: DeepSeek Harness log decode is quadratic

Omarchy's Agents panel reads DeepSeek Harness (dsh) session logs in `dsh_decompress` (`shell/plugins/agents/collectors.py`). dsh writes a log as many small zstd frames. After each frame, the function takes `decompressor.unused_data`. That is a copy of the rest of the log. So the decode time grows with the square of the number of frames.

## Run

Needs [uv](https://docs.astral.sh/uv/). The script downloads `collectors.py` from upstream at commit `3563cc9e` and decodes generated logs.

```sh
uv run --python 3.14 --no-project repro.py
```

## Result

Upstream `3563cc9e`. Each time the frame count doubles, the time goes up by 5 to 6 times:

```
omacom/omarchy 3563cc9e, Python 3.14.6
 2000 frames,  4230 KiB log:   0.30 s (8001 KiB out)
 4000 frames,  8459 KiB log:   1.48 s (16003 KiB out)
 8000 frames, 16920 KiB log:   8.73 s (32007 KiB out)
```

With the fix (each frame is a slice of one `memoryview`, found with `zstd.get_frame_size`). The time grows linearly:

```sh
OMARCHY_REPO=Hebilicious/omarchy-fork OMARCHY_COMMIT=36325d595dcebbda9379e304dc5e7c62a1946260 uv run --python 3.14 --no-project repro.py
```

```
Hebilicious/omarchy-fork 36325d595dcebbda9379e304dc5e7c62a1946260, Python 3.14.6
 2000 frames,  4230 KiB log:   0.01 s (8001 KiB out)
 4000 frames,  8459 KiB log:   0.03 s (16003 KiB out)
 8000 frames, 16921 KiB log:   0.05 s (32007 KiB out)
```

On a real machine (2,569 dsh logs, 1.6 GB), one 58 MB log took 188 s and one deepseek or openrouter refresh took more than 30 minutes. Refreshes queued on the scan lock, and each used one CPU core.

## Fix

Pull request: https://github.com/omacom/omarchy/pull/21285 (issue: https://github.com/omacom/omarchy/issues/21284). Fork copies: https://github.com/Hebilicious/omarchy-fork/pull/2, https://github.com/Hebilicious/omarchy-fork/issues/1.
