# 修改 Nekuro 主页

[编辑 profile.yml](https://github.com/nekuro-link/nekuro-link/edit/main/profile.yml) · [查看自动生成记录](https://github.com/nekuro-link/nekuro-link/actions/workflows/profile.yml) · [查看主页](https://github.com/nekuro-link)

登录后打开编辑链接，修改需要的行，点击 **Commit changes…**，选择直接提交到 `main` 并确认。如果选择了新分支，合并到 `main` 后才会生效。

- `name` 是对话框里显示的名字，不会更改账号名。
- `intro` 是个人介绍，每项另起一行。保留英文双引号，用空格缩进。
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

## 确认结果

在 Pixel profile 的最新一次运行中，绿色对勾代表成功。若出现红叉，打开失败的运行，点击 **render → Render desktop and mobile images**，按提示修正配置并重新提交。渲染失败时会保留上一次发布的图片。若更改了配置但图片内容相同，不产生额外提交。

工作流生成四套 SVG，同时更新 README 里的图片版本和替代文字。无需编辑生成文件。四季横幅继续由 Forest seasons 按北京时间单独更新。

字体为 [Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font) 12px proportional zh_hans，字体与许可文件保存在 [.github/profile/font](.github/profile/font)。
