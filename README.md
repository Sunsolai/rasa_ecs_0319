# Rasa 电商客服助手（rasa_ecs_0319）

基于 **Rasa Pro CALM** 的中文电商客服对话系统，覆盖订单、物流、售后等业务流程，并集成 **GraphRAG（Neo4j）** 做商品知识问答。

## 功能概览

| 模块 | Flow | 说明 |
|------|------|------|
| 账号 | `switch_user_id` | 切换当前会话用户 ID（演示/测试） |
| 订单 | `query_order_detail` | 查询进行中或近 3 日已完成订单详情 |
| 订单 | `modify_order_receive_info` | 修改收货人姓名 / 电话 / 地址 |
| 订单 | `cancel_order` | 取消待支付或待发货订单 |
| 物流 | `query_logistics_companys` | 列出支持的快递公司 |
| 物流 | `query_shipping_order_logistics` | 查询已发货订单物流轨迹 |
| 物流 | `logistics_complaint` | 针对已发货/已签收订单提交物流投诉 |
| 售后 | `postsale` | 退款 / 退货 / 换货申请 |
| 对话修复 | `pattern_chitchat` / `pattern_cannot_handle` | 闲聊与无法处理时的回复（可 rephrase） |
| 知识检索 | `pattern_search` + `EnterpriseSearchPolicy` | 商品知识图谱问答（GraphRAG） |

业务数据落在 **MySQL**；商品目录与属性检索落在 **Neo4j**。

## 技术架构

```text
用户消息
  → SearchReadyLLMCommandGenerator（通义 Qwen）
  → FlowPolicy（业务流程） / EnterpriseSearchPolicy（知识问答）
  → Custom Actions（actions/，读写 MySQL）
  → Contextual Rephraser（回复润色）
  → GraphRAG（addons/information_retrieval.py，Neo4j 混合检索 + Text2Cypher）
```

- **对话编排**：Rasa CALM Flows（`data/flows/`）+ Domain（`domain/`）
- **LLM**：阿里云 DashScope 兼容接口（`qwen-plus` 等，见 `endpoints.yml`）
- **嵌入**：本地 `bge-base-zh-v1.5`，经 FastAPI 服务暴露（默认 `localhost:10010`）
- **向量库 / 图谱**：Neo4j（向量索引 + 全文索引 + Cypher）
- **业务库**：MySQL（订单、物流、售后、收货地址等）

## 目录结构

```text
.
├── actions/                 # 自定义 Action（订单 / 物流 / 售后）
│   ├── action_order.py
│   ├── action_logistics.py
│   ├── action_postsale.py
│   ├── db.py                # SQLAlchemy 会话（读环境变量）
│   └── db_table_class.py    # ORM 模型
├── addons/                  # GraphRAG 与嵌入相关
│   ├── information_retrieval.py  # GraphRAG（EnterpriseSearchPolicy 向量存储）
│   ├── create_indexing.py        # Neo4j 向量/全文索引构建
│   └── embed_service.py          # Embedding HTTP 服务
├── data/flows/              # CALM 业务流程定义
├── domain/                  # slots / responses / actions 声明
├── e2e_tests/               # 端到端测试用例
├── examples/                # 小工具与示例脚本
├── config.yml               # NLU/Policy 管道
├── endpoints.yml            # Action、NLG、model_groups、Neo4j
├── credentials.yml          # 渠道凭证（默认 REST）
├── gen_data.py              # 演示数据生成
├── rephrase-config.yml      # 回复重述配置
└── .env.example             # 环境变量模板（勿提交真实密钥）
```

## 环境要求

- Python 3.10+（建议与本机 Rasa Pro 环境一致）
- [Rasa Pro](https://rasa.com/docs/rasa-pro/)（CALM / FlowPolicy / EnterpriseSearchPolicy）
- MySQL 8.x（库名默认 `ecs`）
- Neo4j 5.x（含向量与全文索引能力）
- 本地嵌入模型权重：`models/bge-base-zh-v1.5/`（不纳入仓库，需自行下载）
- 通义 / DashScope API Key（或自行改 `endpoints.yml` 中的 `model_groups`）

主要 Python 依赖（按模块，安装时以你的 Rasa 环境为准）：

- `rasa` / `rasa-sdk`
- `sqlalchemy`、`pymysql`
- `neo4j`、`neo4j-graphrag`
- `langchain`、`langchain-community`
- `sentence-transformers`、`jieba`
- `fastapi`、`uvicorn`（嵌入服务）
- `python-dotenv`、`faker`（可选，生成演示数据）

## 快速开始

### 1. 克隆与环境变量

```bash
git clone https://github.com/Sunsolai/rasa_ecs_0319.git
cd rasa_ecs_0319
cp .env.example .env
```

编辑 `.env`，至少填写：

| 变量 | 用途 |
|------|------|
| `API_KEY` | LLM / Embedding 调用密钥 |
| `DB_*` | MySQL 连接 |
| `NEO4J_*` | Neo4j 连接 |

**切勿将 `.env` 提交到 Git。**

### 2. 准备 MySQL

1. 创建数据库 `ecs`（或与 `DB_NAME` 一致）。
2. 导入表结构后，可用 ORM 对照 `actions/db_table_class.py`。
3. （可选）生成演示数据：

```bash
python gen_data.py
```

### 3. 准备 Neo4j 与嵌入服务

1. 将商品知识图谱导入 Neo4j（可用 `neo4j-admin database load` 等，见 `addons/create_indexing.py` 顶部注释）。
2. 下载 [BAAI/bge-base-zh-v1.5](https://huggingface.co/BAAI/bge-base-zh-v1.5) 到 `models/bge-base-zh-v1.5/`。
3. 启动嵌入服务：

```bash
python addons/embed_service.py
# 监听 http://0.0.0.0:10010 ，提供 POST /embeddings
```

4. 构建向量与全文索引：

```bash
python addons/create_indexing.py
```

### 4. 训练与运行助手

```bash
rasa train
rasa run
```

另开终端与助手对话（或使用 Inspector）：

```bash
rasa shell
```

自定义 Action 由 `endpoints.yml` 中 `action_endpoint.actions_module: "actions"` 加载；使用 Rasa Pro 时按官方方式一并启动 Action 执行环境。

### 5. 端到端测试

```bash
rasa test e2e e2e_tests/e2e_test.yml
```

测试覆盖切换用户、查物流、投诉、取消订单等路径；结果可参考 `e2e_coverage_results/`。

## 核心模块说明

### CALM Flows

流程定义在 `data/flows/*.yml`。订单相关 Action 通过 slot `goto` 区分不同订单过滤条件（例如仅「已发货」、或「待支付/待发货」），由 `action_ask_order_id` 统一拉单并以按钮让用户选择。

### Custom Actions

| 文件 | 职责 |
|------|------|
| `action_order.py` | 选单、订单详情、省市区级联、改地址、取消订单 |
| `action_logistics.py` | 快递公司列表、物流轨迹、投诉选项与落库 |
| `action_postsale.py` | 售后明细选择、类型/原因、提交售后 |

### GraphRAG（`addons.information_retrieval.GraphRAG`）

在 `config.yml` 中挂到 `EnterpriseSearchPolicy.vector_store`：

1. LLM 路由：识别入口节点类型（Category / Trademark / SPU / SKU / Attr / User 等）与实体  
2. 混合检索：向量 + 全文（jieba）取候选节点  
3. Text2Cypher：生成 → 校验 → 校正 → 执行  
4. 将检索结果返回给策略生成回复  

连接信息来自 `endpoints.yml` 的 `vector_store`（`${NEO4J_*}`）。

### 回复重述

`endpoints.yml` 启用 `nlg.type: rephrase`，闲聊与无法处理等 response 可带 `metadata.rephrase`；模板见 `default_rephrase_prompt_template.jina2`。

## 配置要点

- **语言**：`config.yml` 中 `language: zh`
- **命令生成**：`SearchReadyLLMCommandGenerator` + `model_group: qwen`
- **策略**：`FlowPolicy` + `EnterpriseSearchPolicy`（`flow_retrieval.active: false`）
- **模型组**：`endpoints.yml` → `model_groups`（可切换 `qwen` / 自托管 `qwen3_8b` 等）

## 安全说明

- `.env`、本地密钥、模型权重不进入仓库（见 `.gitignore`）
- 数据库与 Neo4j 密码一律通过环境变量注入
- `credentials.yml` 仅含本地 REST 示例；生产渠道密钥请放本地覆盖文件或密钥管理，勿提交

## License

仅供学习与项目演示使用。若需开源协议，可自行补充 LICENSE。
