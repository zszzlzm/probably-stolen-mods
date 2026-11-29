# 生成脚本（唯一入口）

调用扩散模型只走这两个脚本，不许再手拼 python -c。

| 脚本 | 作用 |
|---|---|
| `comfy_guard.py` | 生成前的环境闸：服务在不在 / 启动参数对不对 / 队列空不空 / 显存够不够 |
| `genimage.py` | 参数闸 + 调 `tools/qwen_gen` + 结果闸 |

## 用法

```bat
REM 只体检
python scripts\comfy_guard.py

REM 试算（不花显存）
python scripts\genimage.py --route edit --ref refs\gen\r15_view_s1103.png ^
    --prompt-file prompts\topdown.txt --seeds 1401 --dry-run

REM 真跑
python scripts\genimage.py --route edit --ref refs\gen\r15_view_s1103.png ^
    --prompt-file prompts\topdown.txt --seeds 1401 1402 --name r15_top

REM 文生图
python scripts\genimage.py --route t2i --size 768x1024 ^
    --prompt-file prompts\topdown.txt --seeds 1501 --name r15_demo
```

## 闸门清单

| 阶段 | 拦住什么 | 退出码 |
|---|---|---|
| 前检 | t2i 给了参考图 / edit 没给参考图 / 参考图不存在 / size 不是 8 的倍数 / size 和参考图算出的画布不一致 / 提示词为空或过长 | 2 |
| 环境 | ComfyUI 没开 / 用 `--highvram` 起的（16 GB 卡会换页到 20 s/it）/ 队列非空 / 显存被占 | 2 |
| 生成 | qwen_gen 报错 | 4 |
| 后检 | 文件没生成 / 文件过小 / **输出尺寸 ≠ 画布（说明参考图没进编码器，退化成 t2i）** / 几乎是空白图 / manifest 没记全 | 3 |

后检里的尺寸核对是 2026-11-28 那次事故的教训：Autogrow 输入用嵌套字典传参考图，节点静默当没有参考图，
画布退回 `resolution²`，四张"编辑图"其实全是 t2i。现在尺寸不对会当场失败，不会混进 `refs/gen`。

## 已知环境事实

* 启动参数必须**不带** `--highvram`：9.4 GB 文本编码器 + 7.3 GB UNet 同时在 16 GB 卡上驻留会换页，
  3 it/s 掉到 20 s/it。安全组合：`--windows-standalone-build --port 8188 --listen 127.0.0.1 --cache-none`。
* 一张 768×1024、25 步约 **16 秒**。
* `--cache-none` 每次用完卸载模型，所以连续多张时每张都要重新加载，但不会互相挤。
