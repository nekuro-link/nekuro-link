# 修改 Nekuro 主页

[编辑 profile.yml](https://github.com/nekuro-link/nekuro-link/edit/main/profile.yml) · [查看自动生成记录](https://github.com/nekuro-link/nekuro-link/actions/workflows/profile.yml) · [查看主页](https://github.com/nekuro-link)

登录后打开编辑链接，修改需要的行，点击 **Commit changes…**，选择直接提交到 `main` 并确认。如果选择了新分支，合并到 `main` 后才会生效。

## 中英文切换

[中文主页](https://github.com/nekuro-link) 顶部的 English 木牌打开 [英文版](README.en.md)，点击简体中文木牌返回主页。两个页面都通过浏览器的 `prefers-color-scheme` 选择深浅色，宽度不超过 767 像素时选择手机版。季节与昼夜仍按北京时间变化。

日常只改 [profile.yml](profile.yml)。提交中文简介或项目后，Pixel profile 会翻译变动的内容，保留其余译文，同时更新两个页面。改项目顺序不会打乱对应的英文。

- `name` 是对话框里显示的名字，不会更改账号名。
- `intro` 是中文个人介绍，翻译时会将各行合为一段，每项另起一行。保留英文双引号，用空格缩进。
- `projects` 是探索日志，按排列顺序显示。复制一整组即可增加项目。图标可用 `map`（地图）、`camera`（相机）、`monitor`（显示器）、`book`（书）、`bag`（背包）。省略 `icon` 时使用书。
- `skills` 是技术背包，每行一项。只写名称即可自动匹配像素图标，无需提供图片地址。电脑每排六项，手机每排三项。

在 `projects` 末尾、`skills` 上方追加项目时，可以复制以下三行，保留行首空格。

```yaml
  - title: "项目名"
    icon: book
    description: "用一句话介绍自己做了什么。"
```

在 `skills` 末尾追加一行即可增加技术。

```yaml
  - "OpenCV"
```

图标会优先使用手绘图案，再从仓库内的 [Simple Icons 像素图标库](.github/profile/icons) 按技术名称匹配，忽略大小写及常见空格、连字符。部分名称按技术类别选图，例如 STM32 显示芯片，FAST-LIO2 显示雷达。未匹配的名称会得到由名字决定的像素机器人，显示的技术名称不会变化。

如果要暂时隐藏整栏，删掉该栏原来的列表，改写为 `projects: []` 或 `skills: []`。仓库和提交历史都是公开的，请勿填入密钥或私人信息。

## 英文自动翻译

翻译在 GitHub Actions 的运行器内完成。需要新译文时，任务会下载或恢复 [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) 和 [llama.cpp](https://github.com/ggml-org/llama.cpp)，校验文件后运行。无需填写翻译服务密钥。只更新技术栈、名字或图标时会跳过模型下载。

[译文对照表](.github/profile/translations.json) 由任务维护，按中文原文匹配。若需要润色，在表中找到对应原文，只修改右侧的英文并保存。之后只要原文不变，手动润色就会保留。修改简介中的一句话会重新翻译整段简介。项目标题和描述分别更新。

## 确认结果

在 Pixel profile 的最新一次运行中，绿色对勾代表成功。若出现红叉，打开失败的运行，查看 **render** 中失败的步骤。若下载超时，可点击 **Re-run failed jobs** 重试。若新译文遗漏技术名称或含有字体不支持的字符，可在译文对照表对应分组里填写这条中文原文和英文译文。翻译或渲染失败时，两个页面都保留上一次发布的内容。若更改了配置但图片内容相同，不产生额外提交。

工作流为每种语言各生成四套 SVG，同时更新 `README.md` 和 `README.en.md` 里的图片版本和替代文字。姓名和技术栈由两种语言共用。无需编辑生成文件。四季横幅继续由 Forest seasons 按北京时间单独更新。

字体为 [Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font) 12px proportional zh_hans，字体与许可文件保存在 [.github/profile/font](.github/profile/font)。

## 森林和黑猫

[Forest seasons](https://github.com/nekuro-link/nekuro-link/actions/workflows/forest.yml) 按北京时间换图。3、6、9、12 月的第一天分别进入春、夏、秋、冬。横幅跟随时间，介绍卡片和技术背包仍跟随访客的深浅色设置。

| 北京时间 | 黑猫在做什么 |
| --- | --- |
| 05:30–09:30 | 醒来，伸个懒腰 |
| 09:30–12:00、14:30–17:30 | 坐在石头上看林间小路 |
| 12:00–14:30 | 晒太阳、打盹，有 15% 的概率遇见小狐狸 |
| 17:30–19:30 | 扑蝴蝶，冬天换成接雪花 |
| 19:30–23:00 | 在灯笼旁赏月，有 5% 的概率看到流星。除夕至正月初三优先展示红灯笼和烟花 |
| 23:00–次日 05:30 | 蜷起来睡觉 |

狐狸和流星按日期各抽一次，所有访客看到同一场景。GitHub 排队或图片缓存可能让切换稍有延迟。

想提前看某个场景，打开 **Forest seasons → Run workflow**，在 main 分支选季节和场景，运行后会暂时更换公开主页横幅。两个选项都选 `auto` 可以立即恢复作息，也可等待下次定时运行。

- `wake` 伸懒腰、`nap` 午睡、`guest` 狐狸、`play` 扑蝶或接雪花、`meteor` 流星、`sleep` 熟睡、`feed` 小鱼干。
- `dawn`、`day`、`dusk`、`night` 为四个时段的常规姿势。`fest` 固定为冬夜烟花，`rain` 展示所选季节的雨景。
- 要调概率，修改 [.github/forest.py](.github/forest.py) 的 `FOX_PERCENT` 或 `METEOR_PERCENT`，取值 0 到 100。春节日期表依据[香港天文台公历与农历对照表](https://www.hko.gov.hk/en/gts/time/conversion.htm)整理，已包含到 2050 年。之后可继续补充 `NEW_YEAR`。

## 天气、月相与林中访客

[Forest seasons](https://github.com/nekuro-link/nekuro-link/actions/workflows/forest.yml) 同时负责天气和图鉴。横幅按季节、北京时间日期和时段模拟晴朗、阴天、薄雾、细雨、雷雨或飘雪。冬季以雪代雨，雷雨仅在夏季自动出现。不获取地理位置和当地气象信息。

- [Astronomy Engine](https://github.com/cosinekitty/astronomy) 计算当日北京时间 21 点的月相和月面照亮比例，夜景按盈亏绘制月亮。午夜和作息切换时刷新。日期、月亮朝向与亮度用于像素画，未模拟所在地的月出月落。
- 动物图鉴和四季收藏是主页的公开记录。每次发布时点亮当时的访客与季节宝物，保存在 [record.json](assets/field/record.json)。手动切换场景也会计入，换季后不清空。无需访客操作，不记录任何个人浏览历史。
- [场景生成器](.github/field/publish.py) 只更新横幅、图鉴、收藏及宝箱。生成的 SVG 放在 [assets/field](assets/field)，没有新增脚本交互。原来的投喂和宝箱仍可独立展开。

## 贡献森林与像素成就

[Contribution forest](https://github.com/nekuro-link/nekuro-link/actions/workflows/grove.yml) 每天北京时间 00:23、06:23、12:23、18:23 检查一次。需要立即刷新时，选择 **Run workflow** 和 main 分支。工作流使用仓库自带的 GitHub Actions 令牌，无需配置个人令牌。它只在内容变化时提交，运行失败会保留已发布版本。

- 一棵树对应一个自然月，采用 GitHub 贡献日历日期与对外可见的数量，按北京时间选择展示年份。次年 1 月 1 日开始新一片森林。GitHub 的统计和任务排队都可能有延迟。
- 创建公开仓库、北京时间 23:00 至次日 05:00 前提交代码、上线投喂彩蛋、自己拥有的公开仓库收到星标、连续 7 天有贡献、自然年累计 100 次贡献，分别点亮六枚徽章。夜间提交按作者时间判断，点亮前检查本人在各公开仓库默认分支最近的 100 次提交。
- 已获得的徽章保存在 [unlocked.json](assets/grove/unlocked.json)，跨年保留。修改个人介绍和技术栈仍然只需要编辑 [profile.yml](profile.yml)。
- [生成逻辑](.github/grove/update.py) 与 [月度森林绘制](.github/grove/trees.py) 分开维护。首页不包含预览的模拟开关和示例数据。

## 神秘宝箱

宝箱里的宝物跟随 **Forest seasons** 的季节选项。春天是樱花信笺，夏天是萤火小灯，秋天是枫叶书签，冬天是初雪结晶。选择自动季节后，每年 3、6、9、12 月初与横幅一起换季。访客点开即可看到当季动画，再点一次就能收起。投喂入口独立保留。

如要修改宝物，编辑 [.github/forest.py](.github/forest.py) 的 `TREASURES` 和 `TREASURES_EN`，在安装了 `.github/profile/requirements.txt` 所列依赖的环境运行 `python .github/grove/artwork.py`，把生成的 `assets/treasure` 一并提交。
