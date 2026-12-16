# 备忘录：NVIDIA App「连接智能体和应用」(MCP) 功能

- **日期**：2026-12-06
- **环境**：本机 Windows，NVIDIA App（支持 MCP 的版本，≥ 11.0.9.565）
- **结论**：✅ 可用。已实测：MCP 服务器在线、握手成功、只读工具调用成功、共发现 12 个工具。

---

## 1. 功能简介

NVIDIA App 11.0.9.565（2026 年 10 月）在设置中新增「连接智能体和应用」（Connect Agents & Apps）板块，内含开关「**允许 AI 智能体控制 NVIDIA App**」（默认开启，曾引发讨论）。

作用：在本机启动一个基于 **MCP（Model Context Protocol）** 的服务器，让本机的 AI 助手/智能体通过它查询信息并控制 NVIDIA App 的功能（游戏启动、画质优化、录制截图、驱动管理等）。

## 2. 技术要点（实测验证）

| 项目 | 值 |
|---|---|
| 端点 | `http://127.0.0.1:13508/mcp`（仅 loopback，外部机器无法访问） |
| 协议 | MCP / JSON-RPC 2.0，Streamable HTTP 传输 |
| 必需请求头 | `Content-Type: application/json`、`Accept: application/json, text/event-stream` |
| 服务器标识 | `serverInfo: nvidia-app 1.0.0`，协商 `protocolVersion: 2025-11-25` |
| 会话机制 | `initialize` 响应头返回 `Mcp-Session-Id`；后续请求需携带该头 |
| 实测怪癖 | 发送 `notifications/initialized` 通知会返回 404（"Session not found or expired"），但不影响后续调用——可跳过该步骤 |

**最小调用流程**：

1. POST `initialize` → 从响应头取 `Mcp-Session-Id`
2. POST `tools/list`（带会话头）→ 获取工具清单
3. POST `tools/call`（带会话头）→ 执行具体工具

NVIDIA 官方文档另提到一种 stdio 桥接（命名管道中继）接入方式；主开关关闭时桥接不会启动服务器。

## 3. 本机实测结果（2026-12-06）

- MCP 开关：**开启**（服务器正常响应）
- 驱动：已装 **617.14**（Game Ready）；可更新到 **621.47**（2026-12-01 发布）；可回滚至 **596.36**
- Overlay：关闭状态；未录制；即时回放关；高光开；麦克风关
- 当前运行游戏：无
- 已发现 **26 个**游戏/应用：黑神话：悟空、ELDEN RING、英雄联盟、只读类独立游戏若干、Hades、星露谷、Bilibili 等
- 注意：部分游戏（如 Cuphead、Graveyard Keeper）无法应用画质预设，NVIDIA App 提示需将桌面分辨率改为 2560x1440

## 4. 工具清单（共 12 个）

### 只读类（安全，可随时调用）

| 工具 | 用途 |
|---|---|
| `nvapp_overlay_get_status` | Overlay 整体运行状态（录制/回放/统计/音频/滤镜等） |
| `nvapp_overlay_get_current_game_info` | 当前运行的游戏（名称、PID、是否全屏） |
| `nvapp_client_get_applications` | 列出已发现的游戏/应用、优化状态与可用预设 |
| `nvapp_client_get_driver_status` | 已装驱动、推荐驱动、可回滚版本 |
| `nvapp_client_get_driver_release_notes` | 驱动发布说明（参数 `driver: "INSTALLED"`） |
| `nvapp_client_get_laptop_features` | 笔记本 Battery Boost / Whisper Mode 设置 |

### 改变状态类（调用前应先确认）

| 工具 | 用途 |
|---|---|
| `nvapp_overlay_capture` | 开/关录制、即时回放、高光；保存回放片段；截屏 |
| `nvapp_overlay_configure_filters` | RTX Dynamic Vibrance 滤镜开/关 |
| `nvapp_overlay_configure_stats` | 性能统计悬浮层开/关 |
| `nvapp_client_launch_application` | 启动游戏/应用 |
| `nvapp_client_set_game_optimization` | 应用优化预设（Performance / Balanced / Recommended / Quality / Revert），可选 AC/电池电源配置 |
| `nvapp_client_set_laptop_feature` | 设置 Battery Boost / Whisper Mode |

## 5. 安全与使用建议

1. 该开关**默认开启**：本机任意程序都能经此端口控制 NVIDIA App 功能（仅 loopback 可达，外网无法连接，但本地恶意软件可利用）。
2. 如不使用 AI 智能体，建议在 NVIDIA App 设置中关闭「允许 AI 智能体控制 NVIDIA App」。
3. 让 AI 调用改变状态的工具（录制、启动游戏、改设置）前建议先确认；**驱动安装/回滚**风险较高，务必谨慎。
4. 实测观察：当时进程列表和 `Get-NetTCPConnection` 未显示 NVIDIA 进程/监听（可能权限可见性问题），但端口实际可达——排查时以 HTTP 探测为准。

## 6. 可复用的探测脚本（本工作区）

| 文件 | 用途 |
|---|---|
| `nv-mcp-check.ps1` | 进程/端口/HTTP 连通性初检 |
| `nv-mcp-tools.ps1`、`nv-mcp-tools2.ps1` | MCP 握手 + tools/list |
| `nv-mcp-call.ps1` | 只读工具调用示例（tools/call） |

## 7. 参考资料

- [PCinpact：NVIDIA App 默认允许 AI 智能体接管](https://pcinpact.com/brief-article/lapp-nvidia-laisse-les-agents-ia-prendre-les-commandes-par-defaut/)
- [3DNews：NVIDIA 未经询问向 AI 智能体开放显卡与游戏控制](https://3dnews.ru/1150065/nvidia-bez-sprosa-otkrila-iiagentam-dostup-k-upravleniyu-videokartoy-i-igrami-na-pk-polzovatelya)
- [iXBT：MCP 默认开启与控制能力详情](https://www.ixbt.com/news/2026/10/17/nvidia-bez-sprosa-otkryla-ii-agentam-dostup-k-upravleniiu-videokartoy-i-igrami-eto-nacalo-nagrevat-karty.html)
- [gamegpu：NVIDIA App 更新加入本地 MCP 服务器](https://en.gamegpu.com/news/zhelezo/v-obnovlenie-nvidia-app-dobavili-lokalnyj-server-mcp-dlya-upravleniya-cherez-ii)
- [hardware.com.br：新版 NVIDIA App 的 AI 功能](https://www.hardware.com.br/games/nvidia-app-recurso-de-ia-pc/)
- [NVIDIA/skills 仓库：NVIDIA App MCP 连接文档](https://github.com/NVIDIA/skills/blob/main/skills/nvidia-app/references/connection.md)
- [NVIDIA RTX Spark：设置你的首个 AI 智能体（连接应用）](https://developer.nvidia.cn/rtx-spark-playbooks/start-with-agent)