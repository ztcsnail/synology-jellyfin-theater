# Synology Jellyfin Home Theater (Agent Skill)

一键在 **群晖 Synology NAS** 上搭建 **Jellyfin 私人海报墙影院 + 无损古典音乐库** 的开源 Agent Skill（兼容 Antigravity、Codex、Claude Code）。

## 核心能力

- **开箱即用的 Docker Compose 模板**：内置 Intel 核显硬解（`/dev/dri`）与 `network_mode: host` 网络避坑配置，彻底解决容器内 TMDB 100 秒超时无法刮削海报的问题。
- **三大媒体库一键初始化**：自动生成 `Movies`、`Shows`、`Music` 媒体库配置，默认开启实时监控与简体中文刮削（`zh / CN`），告别繁体简介与随机容器 ID 服务器名。
- **规范化影音整理指南**：解决 OVA 动画被拆成多部电影、公版无损古典音乐（Internet Archive / Musopen FLAC）无专辑封面（`folder.jpg`）等高频痛点。
- **群晖专属排错手册**：覆盖 `sudo /usr/local/bin/docker` 路径坑、首次扫描触发、跨端播放器（IINA / Infuse / Finamp / DS audio）搭配建议。

## 目录结构

```text
synology-jellyfin-theater/
├── SKILL.md                      # Agent Skill 主指令文件
├── README.md                     # 项目说明
├── LICENSE                       # MIT 协议
├── templates/
│   └── docker-compose.yml        # 群晖 Jellyfin 标准部署模板（host 网络 + 硬解）
└── scripts/
    └── setup_libraries.py        # 一键初始化 Movies/Shows/Music 与服务器名称脚本
```

## 安装为本地 Skill

```bash
# Antigravity / 通用 ~/.agents/skills
git clone https://github.com/ztcsnail/synology-jellyfin-theater.git ~/.agents/skills/synology-jellyfin-theater
```

安装后，直接对你的 AI Agent 说：
> “帮我在群晖 NAS 上部署 Jellyfin 私人影院和无损音乐库，把 Movies、Shows、Music 三个库都配好。”

## License

MIT
