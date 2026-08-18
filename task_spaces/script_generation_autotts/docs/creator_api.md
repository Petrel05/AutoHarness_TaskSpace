# ScriptTTS Creator API

Creator API 把当前稳定的 30 集剧本 workflow 暴露为一个本地异步任务接口。它适合接入自己的网页、内部工具或自动化脚本；正式研究实验仍应使用 `long30-run`，以保留完整的审批、快照和证据流程。

## 启动

仅本机使用：

```bash
python3 -m autotts_script.cli creator-web \
  --host 127.0.0.1 \
  --port 8787 \
  --runs-root runs/creator_web
```

对局域网开放时必须配置服务访问令牌：

```bash
export SCRIPTTTS_API_TOKEN='replace-with-a-long-random-token'
python3 -m autotts_script.cli creator-web \
  --host 0.0.0.0 \
  --port 8787 \
  --api-token-env SCRIPTTTS_API_TOKEN \
  --rate-limit-per-minute 60
```

非 loopback 地址没有令牌时服务会拒绝启动。令牌可放在 `Authorization: Bearer ...` 或 `X-ScriptTTS-Token` 请求头中。

接口描述位于：

```text
GET http://127.0.0.1:8787/openapi.json
```

## 创建任务

```bash
curl -sS http://127.0.0.1:8787/api/jobs \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $SCRIPTTTS_API_TOKEN" \
  -d '{
    "provider": {
      "base_url": "https://api.example.com/v1",
      "model": "your-model",
      "judge_model": "your-stronger-judge-model",
      "api_key": "provider-api-key"
    },
    "story": {
      "title": "雾港来信",
      "genre": "家庭悬疑连续短剧",
      "theme": "三代人如何面对一封迟到二十年的信",
      "prompt": "创作一部30集中文连续短剧。每集都要有具体行动、关系变化和后果，线索逐步兑现，结局完成核心人物的选择。",
      "characters": "5-7",
      "required_elements": ["旧信", "港口", "代际秘密"]
    },
    "settings": {
      "token_cap": 700000,
      "timeout_seconds": 180,
      "max_retries": 1
    }
  }'
```

响应中的 `id` 是后续查询使用的任务 ID。当前服务一次只执行一个生成任务；已有任务运行时，新提交返回 `400`，避免多个长任务争抢 token 和本机资源。

`provider.judge_model` 可省略；省略时 judge 与生成使用同一模型。填写后，生成与固定 rubric judge 使用同一端点和 API Key、但使用各自模型 ID，便于保持“生成器 + 更强独立 judge”的研究协议。

`provider.api_key` 只存在于当前任务工作线程内存，不写入任务元数据、prompt、checkpoint、stage event 或浏览器存储。任务记录只保存 `api_key_present: true`。

## 查询进度

列出最近任务：

```bash
curl -sS http://127.0.0.1:8787/api/jobs \
  -H "Authorization: Bearer $SCRIPTTTS_API_TOKEN"
```

查询单个任务：

```bash
curl -sS http://127.0.0.1:8787/api/jobs/JOB_ID \
  -H "Authorization: Bearer $SCRIPTTTS_API_TOKEN"
```

主要字段：

- `status`: `queued`、`running`、`cancelling`、`cancelled`、`completed`、`failed` 或 `interrupted`；
- `progress`、`active_label`、`stages`: 当前阶段和总体进度；
- `usage`: 已完成模型调用的 token 用量；
- `outputs`、`recent_events`: 最近生成、验证和修复活动；
- `script`、`episodes`: canonical 完整剧本及逐集拆分；
- `judge`: 固定 rubric 的质量结果；
- `error`: 失败或中断原因。

服务重启后，先前仍标为运行中的任务会变成 `interrupted`，不会被伪装为完成。运行目录保留 checkpoint，供后续恢复功能或人工研究检查。

## 取消与下载

取消正在排队或运行的任务：

```bash
curl -sS -X POST http://127.0.0.1:8787/api/jobs/JOB_ID/cancel \
  -H "Authorization: Bearer $SCRIPTTTS_API_TOKEN"
```

取消是协作式的：当前网络调用返回后，workflow 在安全检查点停止并保存已产生的证据。

失败、中断或已取消的任务可以在重新提供 memory-only API Key 后从原 checkpoint 继续：

```bash
curl -sS -X POST http://127.0.0.1:8787/api/jobs/JOB_ID/resume \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $SCRIPTTTS_API_TOKEN" \
  -d '{
    "provider": {
      "base_url": "https://api.example.com/v1",
      "model": "your-model",
      "judge_model": "your-stronger-judge-model",
      "api_key": "provider-api-key"
    },
    "settings": {
      "token_cap": 700000,
      "timeout_seconds": 180,
      "max_retries": 1
    }
  }'
```

恢复沿用原任务 case id、prompt、story contract 和 run 目录。checkpoint 会逐调用校验 `purpose`；若当前 workflow 与旧运行在某一步之前已经改变，任务会明确失败而不会错位回放。新 API Key 同样不会落盘。已完成任务不能 resume。

任务完成后下载 canonical Markdown：

```bash
curl -fL http://127.0.0.1:8787/api/jobs/JOB_ID/download \
  -H "Authorization: Bearer $SCRIPTTTS_API_TOKEN" \
  -o script.md
```

canonical 版本包含标题、具体主题、人物表、故事大纲和 30 集正文；场景正文便利导出不能替代 canonical 归档或 judge 输入。

## 状态码与限流

- `200`: 查询、取消、恢复或下载成功；
- `201`: 任务创建成功；
- `400`: 输入不完整、超出允许范围，或已有任务运行；
- `401`: 服务令牌缺失或不正确；
- `404`: 任务或剧本不存在；
- `429`: 超过按客户端地址计算的每分钟请求限制，响应带 `Retry-After`；
- `500`: 服务边界捕获到未预期错误，任务目录会保留脱敏后的错误信息。

## 部署边界

当前接口是单机创作服务，不是多租户 SaaS。若暴露到不可信网络，还应在前面增加 TLS 反向代理、独立用户鉴权、请求体大小限制、持久队列、配额/计费和秘密管理服务。不要把模型供应商 API Key 写进前端静态文件、URL 或版本库。
