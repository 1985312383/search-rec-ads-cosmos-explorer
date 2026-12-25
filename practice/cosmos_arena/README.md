# 🌌 星海引擎 CosmosArena —— 基于 Torch-RecHub 与 gRPC 的动态搜广推微服务沙盒

本项目是 **《搜广推宇宙漫游指南》第七章** 的完整配套实战工程：以 **[Torch-RecHub](https://github.com/datawhalechina/torch-rechub)** 为底层推荐模型与向量索引底座，采用工业界标准的 **`gRPC + Protobuf` 二进制微服务网格**，打通从 **多用户角色扮演实时交互 → 多路协同/生成式语义词元召回 → DIN 注意力精排与 ESMM 两率保序校准 → GSP 二价广告拍卖与 PID 预算平滑 → 60 秒在线经验回放增量微调与零停机双缓冲热切换** 的完整动态闭环。

## ⚡ 30 秒极速启动

环境要求：Python `3.11` 或 `3.12` + `uv`（推荐）。

```bash
cd practice/cosmos_arena

# 1. 一键创建隔离虚拟环境并安装依赖
uv sync

# 2. （可选，仓库已附编译产物）若修改了 proto/cosmos_mesh.proto 可重新生成 gRPC 桩代码
uv run python compile_proto.py

# 3. 启动单进程多端口省内存 gRPC 微服务网格 (< 500MB 内存，默认每 60s 自动增量热更新)
uv run python launch_cluster.py --topology async-mesh --interval 60
```

启动后直接在浏览器打开 👉 **http://127.0.0.1:8080** 即可进入左右分屏的 **「多角色模拟客户端 + 全链路白盒观测驾驶舱」**！

> 如需测试独立操作系统多进程隔离部署（等价于线上多 Pod 模式），可切换参数启动：
> ```bash
> uv run python launch_cluster.py --topology multi-process --interval 60
> ```

## 🧩 微服务端口拓扑

| 端口 | 服务名 | 核心职责与底座模型 |
| :---: | :--- | :--- |
| `:50051` | `FeatureStoreService` (gRPC) | 用户实时历史序列环形队列、曝光去重过滤、实时正负反馈与防遗忘回放样本池 |
| `:50052` | `RecallService` (gRPC) | `Torch-RecHub` `DSSM` (`Faiss` 向量检索) + `HSTU` 时空转导 + `RQVAE` 三级语义词元新品破冰 + 搜索 `BM25` RRF 融合 |
| `:50053` | `RankingService` (gRPC) | `Torch-RecHub` `DIN` 目标注意力精排（含注意力权重白盒提取）+ `ESMM` 全空间两率 + `Isotonic` 保序概率校准 |
| `:50054` | `AdAuctionService` (gRPC) | 自然流 `MMR` 类目多样性打散、`oCPA` 实时竞价、`GSP` 广义二价临界扣费、`PID` 预算平滑与动态 Ad Load 混排 |
| `:50055` | `OnlineTrainerService` (gRPC) | 每 60s（或手动一键快进）执行微批经验回放增量微调，并发下发 `HotSwap` 指令实现读写指针零停机热切换 |
| `:8080` | `BFF Gateway & Cockpit` (HTTP/SSE) | 对外提供分屏交互页面与 SSE 实时观测推送，对内走 100% 真实 TCP gRPC + Protobuf 调用 |
