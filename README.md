# LiZhi · ZhaoPuEE 维护版

这是基于 [turkyden/lizhi](https://github.com/turkyden/lizhi) 的个人维护分支。上游提供了播放器与专辑浏览界面，音乐和封面沿用 [nj-lizhi/song 曲库](https://github.com/nj-lizhi/song)。本仓库的 `main` 已整合以下改动，对应已在 macOS 上验证的桌面版 **1.3.2**。

[下载 macOS Apple Silicon 安装包（DMG）](https://github.com/ZhaoPuEE/lizhi/releases/download/v1.3.2/LiZhi-1.3.2-macOS-arm64.dmg) · [发行说明与 SHA-256 校验文件](https://github.com/ZhaoPuEE/lizhi/releases/tag/v1.3.2)

打开 DMG，将 LiZhi 拖入「应用程序」。此包适用于 M 系列 Mac，采用本机临时签名，未经 Apple 公证。

## Omarchy / Arch Linux

[下载 pacman 安装包与校验文件](https://github.com/ZhaoPuEE/lizhi/releases/tag/omarchy-1.3.2-1)。在下载目录中执行：

```bash
sha256sum -c SHA256SUMS-linux.txt
sudo pacman -U ./lizhi-player-1.3.2-1-any.pkg.tar.zst
lizhi
```

也可从应用启动器打开 **LiZhi**。升级时对新版安装包再次执行 `pacman -U`。收藏、歌单和歌词缓存使用当前 Linux 用户的 WebKit 配置，默认在 `~/.local/share/lizhi/` 和 `~/.cache/lizhi/` 下。

Linux 包与 macOS 版使用同一套搜索、个人音乐库、每日推荐、播放详情、歌词匹配与进度条代码。Linux 快捷键是 **Ctrl+K**。安装包包含曲库索引，启动后可直接搜索；播放音频和首次获取歌词需要联网。

**顶栏与媒体键。** LiZhi 注册标准 StatusNotifierItem 单色音符和托盘菜单。新版 Omarchy 在顶部托盘抽屉里显示，使用 Waybar 的版本需要启用 `tray` 模块。菜单可查看当前曲目、播放/暂停、切歌、打开主窗口或退出。有托盘服务时，关闭窗口会继续后台播放。系统媒体组件可通过 MPRIS 读取封面、曲名、专辑和进度，也可控制播放，例如 `playerctl -p lizhi play-pause`。[Omarchy 顶栏说明](https://github.com/omacom/omarchy/blob/quattro/manual/05-the-top-bar.md)

**云端实测。** 在 x86_64 Arch Linux 中用 pacman 安装产物，再在 Sway/Wayland、WebKitGTK、Waybar 与 Quickshell 托盘组件上运行。通过了鼠标点击和 Ctrl+K 打开搜索、输入法确认保护、搜索「秋天」得到三个录音、在线播放《你好，郑州》版、拖动后歌词同步、系统媒体控制、收藏、自建歌单及每日推荐换批测试。Quickshell 按 `lizhi-symbolic` 解析图标并可触发托盘菜单。下图是该会话的实际截屏。实体机显卡、扬声器及自定义主题还需在对应设备上验证。[查看测试记录](https://github.com/ZhaoPuEE/lizhi/actions/runs/46413769302)

| Ctrl+K 搜索「秋天」 | 《秋天的老狼》播放到 1:00 |
| --- | --- |
| ![Linux 搜索结果](docs/screenshots/wayland-search.png) | ![Linux 播放详情与同步歌词](docs/screenshots/wayland-now-playing.png) |

从本仓库源码重新打包（Arch，需安装 `base-devel`、Node.js、npm 和 Python）：

```bash
npm install --legacy-peer-deps
npm run build
python3 linux/bundle-catalog.py
(cd linux && makepkg -si)
```

## 相对上游新增的功能

- **搜索音乐**。点击左侧搜索框或按 ⌘K，输入「秋天」就能找到《秋天的老狼》的不同录音，按专辑选择后直接播放。
- **我喜欢、歌单、每日推荐**。左侧可查看喜欢的歌曲、创建歌单，或从全曲库随机听 10 首每日推荐。点击「换一批」可重新抽取。收藏和歌单保存在当前设备。
- **当前播放详情**。点击底栏歌名或封面，主内容区会显示专辑封面、进度和滚动歌词。背景取自封面，宽窗口并排展示，窄窗口缩小封面给歌词留出空间。可以直接点侧栏继续浏览，音乐保持播放。
- **歌词与进度**。选中歌曲后，播放器在后台按录音版本预取同步歌词，匹配时核对专辑和时长。命中结果在本机缓存 30 天。缺少对应版本时显示「该版本歌词缺失」，网络错误可以重试。拖动详情页进度条时立即预览时间与歌词，松手后执行一次音频跳转。跳到尚未缓冲的位置仍需等待音源响应。[歌词来源 LRCLIB](https://lrclib.net/)

2026 年 11 月核查了曲库中的 291 条录音，175 条匹配到对应版本的同步歌词（60.1%）。《秋天的老狼》的《你好，郑州》、Imagine-2011 和《勾三搭四》三个版本均已实测。不同录音使用各自的时间轴。

## macOS 真机截图

以下三图截自 Apple Silicon Mac 上运行的 LiZhi 1.3.2。

### 在原窗口看歌词、拖动进度

点击底栏歌名或封面即可进入。已播放部分以细线显示；鼠标移入或拖动时变为绿色并显示滑块。拖动时，时间和当前歌词一起预览，松手才跳转。左栏导航和底部播放器仍可操作。

![《秋天的老狼》播放详情，专辑封面旁显示同步歌词，封面下方为播放进度](docs/screenshots/now-playing.png)

### 搜一个歌名，按专辑选录音

按 ⌘K 输入「秋天」，可以分别选择 Imagine-2011、《你好，郑州》和《勾三搭四》的录音。

![搜索秋天，结果列出《秋天的老狼》的三个版本及各自专辑](docs/screenshots/search.png)

### 每日推荐与个人音乐库

每日推荐从全曲库抽取 10 首，「换一批」可以重新抽取。歌曲右侧的心形用于收藏，加号用于加入歌单。

![每日推荐实机界面，显示换一批、每首歌的收藏和加入歌单按钮，以及左侧音乐库入口](docs/screenshots/daily.png)

## 从源码运行

```bash
npm install --legacy-peer-deps
npm run start
```

运行 `npm run build` 可将生产构建输出到 `dist/`。本页下方的演示、客户端链接和项目介绍来自上游。上游可分别审阅 [⌘K 弹窗修复](https://github.com/turkyden/lizhi/pull/33)、[音乐搜索](https://github.com/turkyden/lizhi/pull/34)、[个人音乐库](https://github.com/turkyden/lizhi/pull/35) 和 [播放详情与歌词](https://github.com/turkyden/lizhi/pull/36)。

---

## 上游项目介绍（原 README）

<h1 align="center">李志 · BB</h1>

<p align="center">开箱即用，一个珍藏了李志音乐作品集的在线播放器</p>

<div align="center">
  <a href="https://lizhi.dengdengju.com" target="_blank">：：：✨ 上游 Live Demo ✨ ：：：</a>
</div>

<br/>

![logos](https://testingcf.jsdelivr.net/gh/turkyden/lizhi/screenshot.png)

## 🌏 永久托管

所有资源托管于 Github 仓库, 使用 [jsdelivr](https://www.jsdelivr.com/) CDN 全球加速，你可以这样下载一首歌：

```
https://testingcf.jsdelivr.net/gh/nj-lizhi/song@master/audio/${专辑名称}/${歌名}.mp3
```

歌单索引 [list.js](https://testingcf.jsdelivr.net/gh/nj-lizhi/song@master/audio/list-v2.js)，会前端开发的小伙伴可以基于曲库资源 DIY 你自己的播放器 ！

```js
[{
  name: "阿兰",
  artist: "专辑-108个关键词",
  url: "https://testingcf.jsdelivr.net/gh/nj-lizhi/song@master/audio/108个关键词/阿兰.mp3",
  cover: "https://testingcf.jsdelivr.net/gh/nj-lizhi/song@master/audio/108个关键词/cover.png",
},
{
  name: "忽然",
  artist: "专辑-108个关键词",
  url: "https://testingcf.jsdelivr.net/gh/nj-lizhi/song@master/audio/108个关键词/忽然.mp3",
  cover: "https://testingcf.jsdelivr.net/gh/nj-lizhi/song@master/audio/108个关键词/cover.png",
}]
```

## 📹 Live 现场

- 2009-我爱南京跨年演唱会
- 2014-IO跨年演唱会
- 2015-看见北京站直播实录
- 2018-洗心革面跨年演唱会

## 💿 作品专辑

| :zap: **LIVE**           | 💿 **专辑**           |
| :------------------------: | :------------------------: |
| 108 个关键词             | 8                        |
| io                       | 1701                     |
| 北京不插电               | 被禁忌的游戏             |
| 动静                     | 梵高先生                 |
| 二零零九年十月十六日事件 | 你好，郑州               |
| 工体东路没有人           | 我爱南京                 |
| 勾三搭四                 | F                        |
| 家                       | 这个世界会好吗           |
| 看见                     | 在每一条伤心的应天大街上 |
| 我们也爱南京             |                          |
| 广场                     |                          |
| 零碎                     |                          |

## 参与贡献

Installed the dependencies of project.

```bash
npm install
```

Run the app with npm script.

```bash
npm run start
```

## TODO

准备申请域名 [www.李志.com](www.李志.com)

- [x] Web PC 端
- [x] 客户端
- [ ] H5 移动端

## 跨平台

基于 [Pake](https://github.com/tw93/Pake) 打包的跨平台客户端应用 App，也支持车载系统中使用。

<table>
  <tr>
        <td>上游客户端下载 ⬇️
            <a href="https://github.com/tw93/Pake/releases/latest/download/LiZhi.dmg">Mac</a>
            <a href="https://github.com/tw93/Pake/releases/latest/download/LiZhi_x64.msi">Windows</a>
            <a href="https://github.com/tw93/Pake/releases/latest/download/LiZhi_amd64.deb">Linux</a>
        </td>
         <td>特斯拉 Model 3
        </td>
    </tr>
    <tr>
        <td><img src=https://cdn.fliggy.com/upic/8pPLed.png width=600/></td>
        <td><video src="https://user-images.githubusercontent.com/24560160/187013816-6630dff6-7ab2-447d-9287-61ac876bc807.mp4"><video></td>
    </tr>
</table>

想提特斯拉 Tesla 的同学，欢迎使用我的[ 👉 引荐链接 ](https://www.tesla.cn/referral/mhha15035)购买 Tesla 产品可获得积分，用于兑换超级充电里程额度、服饰精品和车辆配件等奖品。购车问题也可以找我沟通交流！

## 参考链接

若有一天这个网站挂了，不用的担心，还有很多朋友做了播放器，可以去他们那里听听啦 ~

- https://www.lizhi334.com/
- https://github.com/GoldSubmarine/lizhi

## 支持者

感谢大家对该项目的支持，感谢 [GoldSubmarine](https://github.com/GoldSubmarine) 发起的的音乐资源库 [nj-lizhi](https://github.com/nj-lizhi)
  
以及 [tw93](https://github.com/tw93) 同学提供的跨平台应用打包工具 [Pake](https://github.com/tw93/Pake) 👍

[![Stargazers repo roster for @turkyden/lizhi](https://reporoster.com/stars/turkyden/lizhi)](https://github.com/turkyden/lizhi/stargazers)

更多独立开发 & 潮流软件分享，可以关注我 ~

<img width="300" alt="微信公众号" src="./public/qrcode/wxshop.png">

## 版权声明

MIT

版权全部归于李志先生所有，本人仅从互联网搜集资源进行合并整理。从李志公众号发布的声明来看，他也希望会得到传播，所以我个人贸然建立了此 Repository，并已发送邮件告知李志先生。若邮件回复不允许，我会立即删除。

[MIT](./LICENSE) & Copyright © 1998 - 2026 LiZhi. All Rights Reserveds.
