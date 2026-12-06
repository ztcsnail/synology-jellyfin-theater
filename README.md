# Synology Jellyfin Home Theater (Agent Skill)

> 一套面向 **群晖 Synology NAS** 的私人影院与无损古典音乐库自动化部署技能（Agent Skill），兼容 **Antigravity / Codex / Claude Code**，也支持直接按文档手动一步步搭建。

通过 **Docker + Jellyfin**，你可以把家里的群晖 NAS 变成 24 小时在线的私人影音中心：
- **Movies（电影库）**：自动刮削简体中文简介与高清海报墙；
- **Shows（剧集 / 动画库）**：自动按季/集归档，OVA 动画不再被拆成多部电影；
- **Music（无损音乐库）**：集中管理 `.flac` 无损音乐（支持公版古典音乐 + 作曲家肖像封面），同步兼容群晖自带 Audio Station / DS audio；
- **全自动维护**：三大媒体库全部开启实时监控，后续放入新影片或无损音乐自动扫描入库，无需常开网页。

---

## 目录结构

```text
synology-jellyfin-theater/
├── SKILL.md                      # AI Agent 标准技能说明（触发条件、工作流与排错速查）
├── README.md                     # 详细使用与手动部署说明
├── LICENSE                       # MIT 开源协议
├── templates/
│   └── docker-compose.yml        # 群晖 Jellyfin 标准部署模板（host 网络 + Intel 核显硬解）
└── scripts/
    └── setup_libraries.py        # 一键初始化 Movies/Shows/Music 与服务器名称脚本
```

---

## 前置准备

1. 一台已安装 **Container Manager（Docker）** 的群晖 NAS（支持 Intel 核显硬解更佳）。
2. 已开启群晖 SSH 服务，并可在本地终端通过 SSH 登录（建议配置 `~/.ssh/config` 别名，例如 `synology`）。
3. 规划好群晖上的共享目录（默认路径，可按需调整）：
   - 电影：`/volume1/video/Movies`
   - 剧集 / OVA：`/volume1/video/TV`
   - 无损音乐：`/volume1/music`
   - Docker 配置：`/volume1/docker/jellyfin`

---

## 使用方式一：作为 AI Agent Skill 安装（推荐）

将本仓库克隆到你的本地 Agent Skills 目录：

```bash
# 通用 ~/.agents/skills（Antigravity / Codex / Claude Code 等均可识别）
git clone https://github.com/ztcsnail/synology-jellyfin-theater.git ~/.agents/skills/synology-jellyfin-theater
```

安装完成后，直接对你的 AI 助手说类似的话即可全自动执行：
- “帮我在群晖 NAS（SSH 别名 `synology`）上部署 Jellyfin，配好 Movies、Shows、Music 三个媒体库，服务器名字叫 `NAS影院`。”
- “我 Jellyfin 首页刷不出海报，帮我查一下日志是不是网络问题。”
- “把 `Movies` 里被拆成两部的 OVA 动画整理合并到 `TV` 剧集库里。”
- “帮我给 `/volume1/music/` 下的贝多芬、肖邦、莫扎特、巴赫文件夹配上封面图。”

---

## 使用方式二：手动一步步部署

### 第 1 步：创建目录与部署文件

登录群晖 SSH，创建 Jellyfin 目录与媒体目录：

```bash
mkdir -p /volume1/docker/jellyfin/{config,cache}
mkdir -p /volume1/video/{Movies,TV}
mkdir -p /volume1/music
```

将本仓库的 `templates/docker-compose.yml` 复制到 `/volume1/docker/jellyfin/docker-compose.yml`：

```yaml
services:
  jellyfin:
    image: nyanmisaka/jellyfin:latest
    container_name: jellyfin
    network_mode: host
    volumes:
      - /volume1/docker/jellyfin/config:/config
      - /volume1/docker/jellyfin/cache:/cache
      - /volume1/video:/media:ro
      - /volume1/music:/music:ro
    devices:
      - /dev/dri:/dev/dri
    environment:
      - TZ=Asia/Shanghai
    restart: unless-stopped
```

启动容器（注意群晖下 `sudo` 需使用 `docker` 的绝对路径）：

```bash
cd /volume1/docker/jellyfin
sudo /usr/local/bin/docker compose up -d
```

打开浏览器访问 `http://<你的NAS_IP>:8096` 完成首次管理员账号初始化。

### 第 2 步：一键初始化三大媒体库与简体中文刮削

运行本仓库提供的初始化脚本（自动配置 `Movies`、`Shows`、`Music` 路径、`zh / CN` 简体刮削、实时监控，并将左上角随机容器 ID 改为自定义名称）：

```bash
python3 scripts/setup_libraries.py \
  --config-dir /volume1/docker/jellyfin/config \
  --server-name "NAS影院"
```

重启 Jellyfin 使配置生效：

```bash
sudo /usr/local/bin/docker restart jellyfin
```

### 第 3 步：触发首次扫描

浏览器直接访问媒体库管理页：
`http://<你的NAS_IP>:8096/web/#/dashboard/libraries`

点击页面顶部的 **扫描所有媒体库（Scan All Libraries）**，等待海报墙与曲目自动入库即可。后续放入新文件会自动触发实时监控，无需再手动扫描。

---

## 实战避坑指南（最常见 5 个问题）

### 1. 首页一张海报都没有、扫描极慢？
- **原因**：使用默认 `network_mode: bridge` 时，容器内可能无法正常连通 TMDB，导致每部电影触发 .NET `HttpClient` 默认 **100 秒超时**。
- **解决**：将 `docker-compose.yml` 改为 `network_mode: host`（共享群晖宿主机网络），执行 `sudo /usr/local/bin/docker compose up -d` 重建容器，立刻恢复秒级刮削。

### 2. 群晖终端执行 `sudo docker` 报 `command not found`？
- **原因**：群晖 `sudo` 的默认 `PATH` 不包含 `/usr/local/bin`。
- **解决**：始终使用完整路径 `sudo /usr/local/bin/docker`。

### 3. 电影简介或海报显示为繁体中文？
- **原因**：媒体库语言虽然选了 `zh`，但国家代码（`MetadataCountryCode`）留空时，TMDB 常默认返回港台繁体。
- **解决**：将国家代码设为 `CN`（本仓库脚本已默认设置），在媒体库卡片右下角点 **`···`** → **扫描媒体库** → 选择 **替换所有元数据**。个别未在大陆公映的老片若海报仍为港台版，点影片右下角 **`···`** → **修改图片** → 点主图放大镜即可手动挑选简体或英文原版海报。

### 4. 两集 OVA 动画被拆成两部电影？
- **原因**：多集 OVA（如 1993 年版《铳梦》）放在 `Movies` 目录会被当成独立电影。
- **解决**：移动到 `/volume1/video/TV/剧名 (年份)/Season 01/`，并按 `剧名 S01E01.mkv`、`剧名 S01E02.mkv` 命名，Jellyfin 会自动合并为一部完整剧集。

### 5. 公版无损古典音乐没有专辑封面？
- **免费合法资源**：可从 [Internet Archive](https://archive.org/details/audio_music)（如 Musopen 官方无损全集）、[Musopen](https://musopen.org/music/)、[IMSLP](https://imslp.org/) 获取贝多芬、肖邦、莫扎特、巴赫等公版 `.flac` 录音。
- **封面方案**：在每个作曲家文件夹内放入一张肖像图并命名为 `folder.jpg`，**Jellyfin 与群晖 Audio Station 两边均会自动识别并显示封面**。

---

## 日常多端播放器搭配建议

- **电脑日常观影**：直接浏览器打开 `http://<你的NAS_IP>:8096`；遇到 4K 高码率或特殊音轨怕转码卡顿时，Mac 推荐使用 **IINA** 或 **Infuse** 本地硬解播放。
- **手机 / iPad 听无损音乐**：推荐使用开源免费的 **Finamp**（直连 Jellyfin）或群晖官方 **DS audio**，支持锁屏后台播放且不占手机空间。
- **日常维护**：网页无需常开，Jellyfin 在 NAS 后台 24 小时运行并自动监控新文件。

---

## License

MIT License
