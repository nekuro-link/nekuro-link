## 技术背包图标

本目录的 brands.json 来自 [Simple Icons 16.41.0](https://github.com/simple-icons/simple-icons/tree/16.41.0)，存放名称、颜色和 24 × 24 单色像素掩码。品牌与商标归各自的权利人所有，详见 [许可](LICENSE.md) 和 [声明](DISCLAIMER.md)。

日常使用只需修改仓库根目录的 profile.yml。渲染器不请求在线图片，不需要安装 Node.js。

如需重新制作图标库，在此目录运行以下命令。生成器只读取矢量路径，将其转换为像素数据。

```sh
npm install --ignore-scripts --no-save --package-lock=false simple-icons@16.41.0 @napi-rs/canvas@0.1.80
node compile.cjs
```
