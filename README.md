<div align="center">

# 📺 iptv-sources

**中国大陆 IPTV 公开直播源整理与聚合**

</div>

## 直播源地址

影视仓、TVBox 等支持 M3U 的播放器，可以直接使用下面这个聚合地址：

```
https://raw.githubusercontent.com/myogg/iptv-sources/main/cn_all.m3u8
```

这是本仓库的**完整聚合源**，包含原有频道列表，并加入陕西移动相关直播线路；同一频道的不同线路会作为备用项保留。当前文件共 **381 条播放线路**（频道名称去重后 146 个）。

## 分类别列表

| 文件 | 内容 | 播放线路 |
|---|---|---:|
| [cn_all.m3u8](https://raw.githubusercontent.com/myogg/iptv-sources/main/cn_all.m3u8) | 完整聚合源（推荐） | 381 |
| [cn_shaanxi_mobile.m3u8](https://raw.githubusercontent.com/myogg/iptv-sources/main/cn_shaanxi_mobile.m3u8) | 陕西移动相关线路原始快照 | 186 |
| [cn_cctv.m3u8](https://raw.githubusercontent.com/myogg/iptv-sources/main/cn_cctv.m3u8) | 央视频道 | 82 |
| [cn_province.m3u8](https://raw.githubusercontent.com/myogg/iptv-sources/main/cn_province.m3u8) | 卫视频道 | 110 |
| [cn_pay.m3u8](https://raw.githubusercontent.com/myogg/iptv-sources/main/cn_pay.m3u8) | 付费频道 | 10 |

## 本次合并说明

- 新增来源：[`anbola/tvbox`](https://github.com/anbola/tvbox)，使用其 `lives/main.m3u`。
- 单独保存为 `cn_shaanxi_mobile.m3u8`，便于单独测试和后续替换。
- 同时合并进 `cn_all.m3u8`；按播放 URL 去重，保留原有线路，并追加新增线路。
- 本次导入的是上游文件快照，不代表上游每次更新都会自动同步到本仓库。

## 西安移动宽带使用提醒

上游项目说明其部分线路是在**陕西商洛中国移动宽带**环境下测试的，其中包含 `dbiptv.sn.chinamobile.com` 等运营商 IPTV 地址。西安移动宽带是否能访问这些线路，需要在你家网络和电视盒子上实际测试；部分线路可能有地域、运营商或网络环境限制。

如果某条线路无法播放，可以在播放器中切换同频道的其他备用线路。公开网络直播源可能随时失效，本站不保证所有频道长期可用，也不代表对相关频道内容拥有转播授权。请遵守当地法律法规及上游服务条款。

## 使用方法

在影视仓的「直播」设置中，选择 M3U / 网络直播源，将上面的聚合地址粘贴进去并保存。若你的版本没有独立的 M3U 直播入口，请不要把它填进点播 JSON 配置框。

## 数据来源

- [anbola/tvbox](https://github.com/anbola/tvbox)
- 本仓库原有直播列表及其历史来源

## 许可证与免责声明

本仓库主要用于直播源格式整理与个人网络兼容性测试。上游数据及其内容权利归各自来源和权利人所有；如有侵权或不适宜内容，请联系相应来源处理。
