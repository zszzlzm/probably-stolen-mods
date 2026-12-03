# Play 商店 / Aurora 下载失败 —— 排查记录（已归档）

> **状态：✅ 已解决**（2026-11-27 10:4x）
> 排查周期：2026-11-26 20:47 ～ 2026-11-27 10:49（约 14 小时，跨夜）
> 设备：Xiaomi 24129PN74C ／ HyperOS `OS4.0.4.0.XOCCNXM` ／ Android 17（SDK 37）

---

## 0. 结论（最终版）

**根因在代理链路，不在手机系统。**

旧机场的节点会让手机侧 Java（Conscrypt）/ Cronet 发起的 TLS 握手在发出 ClientHello 后被对端关闭（`EOF` / `net_error -100`），而同一链路上 `curl`、Chrome 正常。更换供应商（AnyTLS 协议）并使用其官方客户端后，Play 商店更新**立即恢复正常**。

### ⚠️ 结论修正声明

排查过程中曾得出「**手机系统层面的 TLS 问题，只能等 HyperOS 更新**」的结论，**该结论是错的**，特此标注。

误判原因（方法论教训）：

1. 所有交叉验证都在**同一条旧链路上**完成——换节点只是换了同一供应商的线路，等于没换变量
2. 当时把「curl/Chrome 能通、Java/Cronet 不通」解释为客户端栈差异，实际是**该链路对特定 TLS 指纹/握手形态的干扰**
3. 缺少最关键的一次对照：**换一家供应商**

以后遇到「某类客户端全都失败、另一类全都正常」的现象，应优先换供应商交叉验证，而不是深入系统层。

---

## 1. 最终修复清单

| # | 问题 | 处理 | 结果 |
|---|---|---|---|
| 1 | 手机代理端口填 `10809`（无监听） | 改为 `10808`（v2rayN 7.x 只有混合端口） | 通 |
| 2 | Play 商店版本过旧（40.1.20，2024-06 构建） | 侧载 54.4.11（APKM，8 个分包） | 已升级 |
| 3 | 国内流量被送出国，微信/推送/输入法全断 | PC 端改「绕过大陆」 | 国内恢复 |
| 4 | **v2rayN 核心起不来，所有节点都用不了** | 升级 sing-box `1.13.12 → 1.14.5` | 核心正常运行 |
| 5 | 手机配置地址是已失效的 `192.168.31.81` | 改为当前有线 IP `192.168.31.239` | 连接正常 |
| 6 | **Play 下载失败（本题）** | 换供应商 + 其官方客户端 | ✅ 正常更新 |

其中第 4 条是这次排查中**最有价值的意外发现**：

```
FATAL decode config: dns.rules[0].preferred_by: json: unknown field "preferred_by"
```

v2rayN 7.25.6 生成的配置用了 sing-box 1.14 才支持的 `preferred_by` 字段，而它自带的 1.13.12 不认识，导致核心启动失败、10808 端口永远起不来。**表现为「所有节点都不能用」，很容易被误判为机场问题。**

---

## 2. 关于 AnyTLS

供应商声称「仅部分客户端支持 AnyTLS」。实测结论：

| 组件 | 版本 | AnyTLS |
|---|---|---|
| v2rayN | 7.25.6 | ✅ 支持（经 sing-box 内核生成 `type: anytls` 出站） |
| sing-box | 1.13.12 → **1.14.5** | ✅ 支持（内核字符串含 652 处 anytls） |
| mihomo | 1.19.25 | ✅ 支持（327 处） |
| Xray | 26.10.21 | ❌ 不支持（0 处），故不能用 Xray 内核跑 AnyTLS |

验证方式：手工构造最小 sing-box 配置直连该节点 → 出口 `143.246.51.242`，1.2 秒，说明协议与节点均正常。

---

## 3. 排查证据（留存）

### 3.1 两边的报错原文

**Play 商店（logcat）**

```
E chromium: ssl_client_socket_impl.cc:924 handshake failed; returned -1, SSL error code 1, net_error -100
E Finsky:background: CronetDownloader: onFailed
    net::ERR_CONNECTION_CLOSED, ErrorCode=5, InternalErrorCode=-100, Retryable=true
I Finsky:background: onTaskProgress ... size: 0/150617      ← 永远 0 字节
```

**Aurora Store（应用内 + logcat tag `ay1`）**

```
javax.net.ssl.SSLHandshakeException: connection closed
    at com.android.org.conscrypt.ConscryptEngineSocket.doHandshake(ConscryptEngineSocket.java:246)
Caused by: java.io.EOFException: connection closed
```

### 3.2 同链路对照（当时的困惑点）

| 客户端 | 结果 |
|---|---|
| 手机 curl（TLS 1.2 / 1.3） | ✅ 8.19MB 文件可下 |
| 手机 Chrome | ✅ 8.19MB 可下 |
| 手机 Java（Conscrypt）/ 平台 Cronet | ❌ 握手即 EOF |
| 电脑 Node（ALPN h2 / http1.1 / 空闲 75s） | ✅ 全部成功 |

### 3.3 扩展排查（均无异常）

- `ip route get <ip> uid 10127` → `dev tun0`（GMS 未绕过 VPN）
- 系统代理清空、Play 数据清除、GMS 回退 26.30.32 + 重启 → 无效
- 日志 SOCKS5 代理抓包：135 个连接里 108 个 `s2c=0`，其中大量为国内域名（当时出口在国外）

---

## 4. 排查中排除的假设（完整清单）

| # | 假设 | 验证 | 结果 |
|---|---|---|---|
| 1 | 端口填错 | 监听与连通实测 | 已修（10809→10808） |
| 2 | 手机走流量而非 Wi-Fi | 出口 IP 对比 | 排除 |
| 3 | 防火墙拦入站 | 局域网实测 | 排除（后确认按网卡不同而异，已绕开） |
| 4 | 节点带宽不足 | 444KB/s 链路复测 | 排除 |
| 5 | Play 商店版本旧 | 40 → 54.4.11 | 排除 |
| 6 | GMS 版本/组件损坏 | 回退 + 重启 | 排除 |
| 7 | GMS 绕过 VPN | 路由表 + netstats | 排除 |
| 8 | 系统代理残留 | 清空复测 | 排除 |
| 9 | 下载队列损坏 | `pm clear` + 重登 | 排除 |
| 10 | DNS 污染 | 解析结果为正常 Google 段 | 排除 |
| 11 | TLS 版本 / ALPN | Node 同上游全通过 | 排除 |
| 12 | 空闲连接被回收 | 1s/30s/75s 空闲后请求均成功 | 排除 |
| 13 | 分流策略错误 | 改「绕过大陆」 | 部分修复，非主因 |
| 14 | **供应商链路** | **换新供应商** | **✅ 真正原因** |

---

## 5. 排查期间搭建的工具（保留）

| 文件 | 说明 |
|---|---|
| `sideload_now.py` | 按设备选择 `arm64_v8a` + 最近密度 + `zh/en` 分包，通过 adb 侧载 APK/APKM/XAPK |
| `侧载助手.cmd` | 双击运行，监视「下载」文件夹自动安装 |
| `sockslog.py` | 日志 SOCKS5 代理（默认 10808→11080），记录目标域名与收发字节，用于定位「请求到底连了哪里」 |

**侧载脚本的已知限制**（记录备查）：

- 系统应用（如 Android System WebView）无法用 adb 更新
- `INSTALL_FAILED_UPDATE_INCOMPATIBLE` = 镜像重签名，不可用
- `INSTALL_FAILED_MISSING_SPLIT` = 变体错误，须选 arm64-v8a + 480dpi
- APKPure 的 XAPK 是 `v7a + mdpi` 通用包，**不适配本机**（arm64-only / 520dpi）
- APKMirror 有 Cloudflare 防护，命令行 403，只能浏览器下载

---

## 6. 环境信息（当时）

- 手机：`24129PN74C`，Android 17 / SDK 37，仅 arm64-v8a，520dpi，国行 ROM
- 电脑：Windows 10.0.26300，v2rayN 7.25.6 + sing-box 1.14.5，监听 `0.0.0.0:10808`（mixed）
- 电脑网卡：排查末期仅剩有线 `192.168.31.239`（WLAN 适配器消失），手机 `192.168.31.48`
- 手机客户端：v2rayNG 2.3.15（SOCKS → 电脑）／最终改用供应商官方客户端

---

## 7. 关键命令备查

```powershell
# 设备与版本
adb devices
adb shell dumpsys package com.android.vending | grep -m1 versionName

# 判断某 UID 的流量走哪张网卡
adb shell ip route get 142.250.21.102 uid 10127

# 查看 VPN 允许/排除的 UID
adb shell dumpsys connectivity | grep -o "VPN:com.v2ray.ang.fdroid.*Uids: <{[^}]*}>"

# 下载行为与失败原因
adb logcat -d | Select-String "onTaskProgress|onFailed|handshake failed"

# sing-box 配置自检（核心起不来时第一时间用它）
sing-box check -c binConfigs\config.json

# 侧载
adb install -r -d app.apk
adb install-multiple -r -d base.apk split_config.arm64_v8a.apk split_config.zh.apk
```

> MIUI 注意：`adb install` 可能报 `INSTALL_FAILED_USER_RESTRICTED`；此时把 APK 推到 `/sdcard/Download/` 用文件管理器点击安装即可。
