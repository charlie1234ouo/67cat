[README-cat2027.md](https://github.com/user-attachments/files/36965753/README-cat2027.md)
# Cat Swapping the Year / 貓咪換年份

![preview](preview.png)

You know that crying cat meme that swaps 2026 for 2027? I wanted my own version, so I made one.
The cat and the numbers are not images — they're all built from characters of the code. Both paws bounce four times, 2 seconds total, and it settles on 2027.

就是那隻哭哭貓把2026換成2027的梗圖，我想自己做一支，就寫了這個。
貓跟數字都不是圖片，是程式碼的字元拼出來的。兩隻手交替彈四下，2 秒，最後停在 2027。

2 seconds, 1080×1920, silent. / 2 秒，1080×1920，無聲。

## How to run / 怎麼跑

1. Click the green **Code** button above → **Download ZIP**
2. Unzip it
3. Double-click `run.bat`

1. 按上面綠色的 **Code** → **Download ZIP**
2. 解壓縮
3. 雙擊 `run.bat`

Wait a bit and the video opens by itself. It's saved in the `out` folder.
The first run downloads what it needs, so you need internet. After that it's fast.

等一下，影片會自己打開，檔案在 `out` 資料夾裡。
第一次跑會下載需要的東西，要有網路，之後就快了。

## Run it manually / 手動跑

If you prefer the terminal: / 想自己打指令的話：

```powershell
winget install --id=astral-sh.uv -e
uv venv --python 3.12
uv pip install -r requirements.txt
uv run render.py cat2027
```

The video lands at `out\formflux_cat2027.mp4`.
影片會出現在 `out\formflux_cat2027.mp4`。

## VS Code panel version / VS Code 面板版

The version with the code panel at the bottom needs ffmpeg:
下面有程式碼面板的那版需要 ffmpeg：

```powershell
winget install --id=Gyan.FFmpeg -e
uv run python make_cat2027_vscode.py
```

The panel scrolls through the real code while the cat bounces the numbers.
面板捲的是真實程式碼，跟著貓彈數字的節奏走。

## Tweak it / 改改看

Want a different cat or a faster bounce? Change the numbers in `episodes/cat2027.py` and run it again.

想改貓的樣子或彈的節奏，改 `episodes/cat2027.py` 裡的數字再跑一次就好。

<sub>Engine: formflux by Sxnjiq, MIT License. The cat episode is mine. / 引擎 formflux by Sxnjiq，MIT 授權。貓這支是我寫的。</sub>
