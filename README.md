# 📺 iptv-sources

**中国大陆公开 IPTV 直播源聚合**

## 一键聚合直播源

影视仓、TVBox 等支持 M3U 的播放器，只需添加这一个地址：

```
https://raw.githubusercontent.com/myogg/iptv-sources/main/cn_all.m3u8
```

当前共 **13,112 条去重后的播放线路**。这不代表有同等数量的不同电视频道，其中包含同一频道来自不同来源的备用线路和地方频道。

## 纳入的来源

- [cs3306/IPTV-Sources](https://github.com/cs3306/IPTV-Sources)
- [best-fan/iptv-sources](https://github.com/best-fan/iptv-sources)
- [CCSH/IPTV](https://github.com/CCSH/IPTV)
- [cupid940322/iptv-playlist](https://github.com/cupid940322/iptv-playlist)
- [anbola/tvbox（陕西移动线路）](https://github.com/anbola/tvbox)
- [fanmingming/live（IPv6线路）](https://github.com/fanmingming/live)
- [Guovin/iptv-api（IPv4/IPv6线路）](https://github.com/Guovin/iptv-api)

另保留本仓库此前已有线路。陕西移动线路也已纳入总表，并保留独立快照：

```
https://raw.githubusercontent.com/myogg/iptv-sources/main/cn_shaanxi_mobile.m3u8
```

## 使用说明

- 影视仓只需订阅 `cn_all.m3u8`，无需逐个添加来源。
- 按主要播放 URL 去重，保留不同线路作为备用。
- 保留频道分组、台标、EPG 标识及来源中已有的备用地址信息。
- 本文件是来源快照合并，不是实时代理；上游列表更新后，需要重新聚合才能同步。
- IPv6 来源也已合并；没有 IPv6 的网络或设备可能无法播放对应线路。
- 陕西移动线路主要来自陕西商洛移动环境，西安移动能否访问需实际测试。

## 免责声明

公开直播源可能失效、限地区、限运营商或要求 IPv6。聚合不代表所有频道均可播放、长期稳定，也不代表对相关内容拥有转播授权。请遵守当地法律法规及上游项目许可。

