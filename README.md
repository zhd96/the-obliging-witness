# The Obliging Witness

An animated Sherlock Holmes puzzle game in English. Plain HTML, CSS and JavaScript: open `index.html` to play.

> **剧透警告 / Spoilers:** `docs/` 文件夹、`CLAUDE.md`、`js/case.js` 和 `js/replay.js` 里有完整真相。想自己破案，请先玩再看。

一个福尔摩斯主题的动画解谜游戏（英文）。1895 年的伦敦雨夜，一位古董钟收藏家死在书房，座钟停在九点二十分。你控制福尔摩斯走进现场，搜证、盘问、解谜、指认凶手。

## 运行

直接用浏览器打开 `index.html`。不需要安装，也不需要构建。

| 操作 | 按键 |
| --- | --- |
| 走动 | 方向键、WASD，或画面下方的按钮 |
| 查看、对话 | 走近后按 E，或直接点击 |
| 跳过开场 | Esc |

## 文件

| 想改什么 | 看哪里 |
| --- | --- |
| 剧情、证据、证词 | `js/case.js` |
| 房间的画 | `js/art.js` |
| 人物外形、手势、道具 | `js/figures.js` |
| 大头像、两幅油画 | `js/portraits.js` |
| 走路和表演的动作控制 | `js/actors.js` |
| 朗读声线 | `js/voice.js`，录音在 `voice/`，清单 `js/lines.js` |
| 配乐 | `js/music.js` |
| 马车、分镜工具 | `js/stage.js` |
| 开场动画 | `js/film.js` |
| 案发重演 | `js/replay.js` |
| 四个谜题 | `js/puzzles.js` |
| 华生的提示 | `js/hints.js` |
| 声音 | `js/sound.js` |
| 各个页面、结局文字 | `js/views.js` |
| 按键和点击 | `js/main.js` |
| 样式 | `css/style.css` |

## 测试

```
pip install playwright && playwright install chromium
python tests/playthrough.py
```

脚本会从头玩到破案，约一分钟。`--film` 只看完开场动画，`--replay` 只看完结局重演，三者可以同时跑。

## 许可 / Licence

| 内容 | 许可 |
| --- | --- |
| 代码 | MIT，见 `LICENSE` |
| 故事、剧本、台词、人物、美术和音乐，包括写在代码文件里的部分 | CC BY-NC-SA 4.0，见 `LICENSE-CONTENT` |

The code is under the MIT licence. The story, script, dialogue, characters, art and music, including those written inside the code files, are under CC BY-NC-SA 4.0: share and adapt them with credit, not for commercial use, and under the same licence. The recordings in `voice/`, also heard in the opening film, are covered by neither. Hobbs, Quill, Leighton, Harlow and Clara were made with [ElevenLabs](https://elevenlabs.io) on its free plan: not for commercial use, and ElevenLabs must be credited. Watson, Holmes, Lestrade, Julian and the constable were made with [Kokoro](https://github.com/hexgrad/kokoro).
