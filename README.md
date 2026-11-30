# 📺 iptv-sources

**精简版中国大陆电视直播源：只收录央视和卫视频道**

## 日常使用（推荐）

影视仓、TVBox 等支持 M3U 的播放器，只需添加这一个地址：

```
https://raw.githubusercontent.com/myogg/iptv-sources/main/cn_cctv_satellite.m3u8
```

仅保留央视和卫视频道，不收录市县地方台、点播内容或 IPv6 专用源。每个频道最多保留 3 条备用线路。

## 自动更新与测速

- GitHub Actions 每天北京时间 **04:00** 自动获取上游列表、筛选频道并更新文件。
- 更新时会并发检测候选线路的 HTTP 响应和首段媒体数据，优先保留响应较快且能成功取到数据的线路。
- 每个频道最多保留 3 条通过检测的线路。
- 内容没有变化时不会产生新提交。
- 也可以在仓库的 **Actions** 页面手动运行 `Update curated CCTV and satellite TV playlist`。
- 上游暂时不可用、没有频道匹配或没有线路通过检测时，任务会失败并保留上一次播放列表，不会用空文件覆盖。

**测速范围说明：** 检测由 GitHub Actions 运行环境发起，不是从用户家里的西安移动宽带发起。它适合剔除明显失效、无法返回媒体数据的线路，并做初步响应排序；不能代表你在影视仓里的真实播放速度，也无法保证长时间播放不卡顿。最终仍需在实际网络中验证。

## 数据来源

- [Guovin/iptv-api IPv4](https://github.com/Guovin/iptv-api)
- [cupid940322/iptv-playlist](https://github.com/cupid940322/iptv-playlist)
- [CCSH/IPTV 精简版](https://github.com/CCSH/IPTV)

## 其他文件

仓库原有的大合集 `cn_all.m3u8` 和陕西移动快照 `cn_shaanxi_mobile.m3u8` 仍然保留，但日常使用请订阅上面的精简版地址。

## 说明

公开直播线路可能因地区、运营商、网络环境或上游调整而失效。自动更新只能同步上游变化并进行基础测速，不能保证每条线路长期可用。
