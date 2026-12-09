# qwen38-vllm 修复说明（2026-12-03）

给 llm 命名空间里 `qwen38-vllm` 的维护同学。

## 结论

`qwen38-vllm` 现在改用**社区第三方**的 GPTQ 4 位量化权重，**不是** Qwen 官方发布的权重：

- 来源：Hugging Face 上的 `SergiioB/Qwen3.8-27B-GPTQ-Int4-sym-G128-MTP-BF16`
- 量化方式：GPTQModel 7.3.2 量化，4 位，分组大小 128，对称量化，MTP 层保留 BF16

对外的模型名仍是 `Qwen/Qwen3.8-27B`，调用方不用改任何东西。

## 原来为什么起不来

依次碰到三个问题：

1. **离线 pip 安装失败。**
   - 报错是缺少 `kernels<0.20,>=0.19.1`。
   - 真正的原因是，pip 在解析 bitsandbytes 时，想把镜像里的 NCCL 2.31.2 降到 torch 指定的 2.30.7。
   - 另外，wheel 是在 Python 3.12 环境下下载的，而镜像跑的是 Python 3.14。
   - 处理：改成 `--no-deps` 只装 bitsandbytes 和 vllm-bnb-plugin 本身，离线安装就成功了。
2. **4 个 worker 之间 NCCL 共享内存初始化失败。**
   - 处理：加了环境变量 `NCCL_SHM_DISABLE=1`，改走 socket 通信。这个设置保留着。
3. **bitsandbytes 加载权重时断言失败。这一步无法修复。**
   - 模型解析为 `Qwen3_5ForConditionalGeneration`。
   - 它的 GDN 层权重 `in_proj_qkv` 会映射到 `in_proj_qkvz` 的几个分片 (0,1,2)，分片号是一个元组。
   - vllm-bnb-plugin 处理不了元组分片号，张量并行切分也按整块连续切而没有按 q/k/v 分开，量化状态的偏移也对不上。
   - 所以在这个 vLLM 版本里，用 bitsandbytes 在线量化官方权重走不通。
   - T4 是 sm75，不支持 FP8，官方的 FP8 版本也用不了。

## 改了什么

- **新增权重目录**：PVC `vllm-models` 上的 `/models/Qwen3.8-27B-GPTQ-Int4`。
  - 共 19.6 GB，18 个文件。
  - 每个大文件的 SHA-256 都和 Hugging Face 上公布的一致。
  - 原来的 `/models/Qwen3.8-27B` 没有动。
- **启动参数**：去掉 bitsandbytes 安装那一行，模型路径改为新目录，去掉 `--quantization bitsandbytes`。vLLM 会根据 `quantize_config.json` 自动识别为 GPTQ。其余参数（端口、并行度、长度和并发限制、解析器等）一律不变。
- **环境变量**：`NCCL_SHM_DISABLE=1`（见上文）。

完整补丁见 `bench/vllm/qwen38-vllm-patch.json`。

## 测试结果

测试环境：iot-w04，4 张 T4，张量并行 4，fp16。

- **启动**：约 1.5 分钟。每张卡加载完还剩约 9.7 GiB，KV 缓存约 25 万 token。
- **结果正确**：
  - "17×23" 回答 391，思考内容被 `--reasoning-parser qwen3` 正确地分到 reasoning 字段；
  - 中文解释 TOCTOU 并给 Python 例子，输出通顺、内容正确；
  - 没有出现 fp16 溢出导致的乱码。
- **速度**：单路约每秒 7 个 token。

**正式部署**：12:38 deployment `qwen38-vllm` 就绪（1/1，pod 在 iot-w04 上）。从 pod 内用 `Qwen/Qwen3.8-27B` 这个名字请求 `localhost:8000/v1/chat/completions`，正常返回，finish_reason 为 stop。

## 建议与注意

- **已清理一个旧 pod。** `qwen38-vllm-86f6b74866-8t4ck` 是 47 天前在 iot-w02 上的，状态 Failed（UnexpectedAdmissionError），重启了 2,924 次。它属于一个期望副本数已是 0 的旧 ReplicaSet，12-03 已删除，不会再被重建。旧的 ReplicaSet 对象（副本数都是 0）都还留着，可以用来回滚。

- **限制已放宽（同日 12:40）。** 最大长度从 8192 改为 `--max-model-len 32768`，并发从 1 改为 `--max-num-seqs 4`，`--max-num-batched-tokens 2048` 不变。原来的 8192 和 1 是当初为 bitsandbytes 设的。12:57 就绪后测试：
  - **KV 缓存**：35.5 万 token，按满长度 32k 算可同时容纳约 10.8 个请求；
  - **长输入**：喂了 26,127 token，问"最后一行的编号是几"，答对（1600），用了 185 秒，基本都花在 T4 处理输入上；
  - **并发**：4 个短问题同时发，全部答对，总共 9 秒。
- **启动变慢了。** 重启一次现在要约 17 分钟：权重加载约 2.5 分钟，按 32k 做显存测算约 12 分钟。就绪探针只是一直显示未就绪，不会杀容器，所以启动不受影响，只是要多等一会儿。如果嫌太慢，可以把长度调回 16k 左右。
- **量化质量没做系统评测。** 这是第三方量化，和官方权重比的质量差异我没有测过。如果对精度敏感，建议先在你们自己的任务上抽查。
- **没有用到 MTP 层。** 权重里带 BF16 的 MTP 层，但没开推测解码。
- **回滚方法。** 把 args 改回原来的 bitsandbytes 版本即可，但那个版本本来就起不来。原来的官方权重目录还在。
