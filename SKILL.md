---
name: synology-jellyfin-theater
description: 在群晖 Synology NAS 上通过 Docker + Jellyfin 一键搭建私人海报墙影院与无损古典音乐库，涵盖 host 网络避坑、Movies/Shows/Music 三大媒体库初始化、简体中文元数据刮削（zh/CN）、OVA 剧集归档规范及公版无损音乐（Internet Archive / Musopen）与作曲家封面自动匹配。
---

# Synology Jellyfin Home Theater Skill

用于在群晖 NAS 上自动化部署、排错与维护 **Jellyfin 私人影院 + 无损音乐库**，适用于 Antigravity / Codex / Claude Code 等 AI Agent。

## 适用场景

- 首次在群晖 NAS 上部署 Jellyfin（含 Intel 核显 `/dev/dri` 硬件解码）。
- 规划与初始化 `Movies`、`Shows`、`Music` 三大媒体库。
- 解决国内网络环境下 `bridge` 模式刮削超时（100s 卡死）、繁体中文元数据、Docker 随机容器 ID 服务器名、OVA 被拆成多部电影等常见问题。
- 从 Internet Archive / Musopen 获取合法公版无损古典音乐（FLAC）并自动匹配作曲家肖像封面 `folder.jpg`。

## 环境约定（严禁硬编码个人敏感信息）

执行前向用户确认或从当前工作区读取以下参数：
- `NAS_SSH_HOST`：SSH 别名（例如 `synology`）
- `JELLYFIN_DIR`：群晖 Docker 配置目录（默认 `/volume1/docker/jellyfin`）
- `VIDEO_DIR`：视频根目录（默认 `/volume1/video`，子目录 `Movies`、`TV`）
- `MUSIC_DIR`：音乐根目录（默认 `/volume1/music`）
- `SERVER_NAME`：自定义服务器名称（例如 `NAS影院`）

## 标准工作流

### 1. 部署与网络避坑（Docker Compose）

使用 `templates/docker-compose.yml`：
- **强制使用 `network_mode: host`**：在群晖宿主机存在代理或特殊 DNS 时，`bridge` 模式常导致容器内无法连接 TMDB，每部影片干等 100 秒超时且无法下载海报；`host` 模式可直接共享宿主机网络。
- **挂载只读媒体目录**：`/volume1/video:/media:ro`、`/volume1/music:/music:ro`。
- **开启核显硬解**：挂载 `/dev/dri:/dev/dri`。
- **群晖 `sudo docker` 路径坑**：群晖 SSH 下 `sudo` 默认不包含 `/usr/local/bin`，重启或重建容器必须使用绝对路径 `/usr/local/bin/docker`：
  ```bash
  ssh -t <NAS_SSH_HOST> "cd /volume1/docker/jellyfin && sudo /usr/local/bin/docker compose up -d"
  ```

### 2. 初始化三大媒体库与简体中文刮削

运行 `scripts/setup_libraries.py`（或在 NAS 上执行），在 `/volume1/docker/jellyfin/config/root/default/` 下生成：
- **Movies**：指向 `/media/Movies`，`PreferredMetadataLanguage=zh`，`MetadataCountryCode=CN`。
- **Shows**：指向 `/media/TV`，`tvshows.collection`，`zh / CN`。
- **Music**：指向 `/music`，`music.collection`，`zh / CN`，开启 `EnableRealtimeMonitor=true`。
- 同步修改 `/volume1/docker/jellyfin/config/config/system.xml` 中的 `<ServerName>`，替换 Docker 随机容器 ID。

### 3. 媒体归档规范

- **电影**：`Movies/片名 (年份).mkv`（或单部电影独立文件夹）。
- **剧集 / OVA**：两集及以上的 OVA（如《铳梦 1993》）必须放入 `TV/剧名 (年份)/Season 01/剧名 S01E01.mkv`，避免在电影库中被拆成多个独立条目。
- **无损音乐封面**：公版 FLAC 通常无内嵌封面，在每个作曲家文件夹放置 `folder.jpg`（可从 Wikipedia REST API 获取公版肖像），Jellyfin 与群晖 Audio Station 均可自动识别。

### 4. 故障排查速查

| 现象 | 根因 | 解决方案 |
| :--- | :--- | :--- |
| 首页无海报，日志每隔 100 秒才切下一部电影 | `bridge` 模式容器不通 TMDB，触发 .NET `HttpClient` 100s 超时 | 改为 `network_mode: host` 并重建容器 |
| 电影简介/片名全为繁体中文 | `options.xml` 中 `<MetadataCountryCode />` 为空 | 设为 `CN`，重启后在媒体库点“扫描媒体库 → 替换所有元数据” |
| 左上角显示一长串随机字母数字 | `system.xml` 中 `<ServerName />` 为空 | 写入自定义名称并重启容器 |
| `sudo: docker: command not found` | 群晖 `sudo` PATH 不含 `/usr/local/bin` | 改用 `sudo /usr/local/bin/docker` |
| 首页看不到新建的 Music 库 | 容器重建后尚未触发首次扫描 | 访问 `http://<NAS_IP>:8096/web/#/dashboard/libraries` 点“扫描所有媒体库” |
