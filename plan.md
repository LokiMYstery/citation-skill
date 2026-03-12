

\---



\# Citation Skill 项目详细文档



\## 1. 项目目标



本项目旨在实现一个供个人使用的 reference 处理 skill。输入是一份参考文献列表，可能来自 `.txt` 或 `.md` 文件，也可能是用户直接粘贴的多行文本。系统需要将这些参考文献逐条拆分、解析、验证、补全、统一结构化，并导出多个结果格式。



这个 skill 的核心目标有五个：



1\. \*\*逐条拆解输入 reference\*\*

2\. \*\*尽可能验证 reference 的真实性\*\*

3\. \*\*多源检索并补全文献信息\*\*

4\. \*\*统一映射到标准 JSON schema\*\*

5\. \*\*导出多个机器可用和人可读的结果文件\*\*



此外，系统还必须生成一份总结报告，报告中要明确说明：



\* 哪些 reference 被成功匹配

\* 哪些 reference 真实性不足或未命中

\* 哪些字段缺失

\* 哪些字段存在多源冲突

\* 最终导出了哪些格式



\---



\## 2. 重要交互要求



\### 2.1 开始任务前必须先确认代码格式



在正式开始生成代码前，agent 必须先向用户确认代码风格和工程格式偏好。

例如至少确认这些内容：



\* Python 版本要求

\* 是否使用 `pydantic`

\* 是否使用 `dataclass`

\* 是否使用 `ruff`

\* 是否使用 `pytest`

\* 是否偏好同步实现还是异步实现

\* CLI 风格偏好

\* 日志格式偏好



如果用户没有明确要求，则默认采用：



\* Python 3.11+

\* `pydantic` 作为 schema 层

\* `httpx` 作为 HTTP client

\* `pytest` 作为测试框架

\* `ruff + black` 作为格式化和 lint 工具

\* 同步实现优先，必要时预留异步扩展点

\* `typer` 作为 CLI 框架



这个“先确认格式”不是建议，而是 agent 的第一步要求。



\---



\## 3. 功能范围



\### 3.1 输入支持



系统需要支持以下输入来源：



1\. 纯文本输入

2\. `.txt` 文件

3\. `.md` 文件



\### 3.2 输入内容特点



输入内容可能是：



\* 一行一条 reference

\* 多行组成一条 reference

\* 有编号，例如 `\[1]`、`1.`、`（1）`

\* 有空行分隔

\* 有 markdown list 前缀，例如 `- `、`\* `

\* 有些内容是完整引用

\* 有些内容只有标题

\* 有些内容是半残缺引用

\* 有些内容可能是伪造或不真实的文献



系统要做的不是简单格式转换，而是一个“\*\*reference ingestion + verification + normalization + export\*\*”流程。



\---



\## 4. 总体处理流程



系统的总体数据管线如下：



\### Step 1: 读取输入



读取 `.txt` / `.md` / 原始文本。



\### Step 2: reference 拆分



把原始内容切分为一条条 reference candidate。



\### Step 3: 初步解析



从每条 candidate 中尽量提取：



\* 可能的 title

\* 可能的 author 信息

\* 可能的 year

\* 可能的 venue

\* 可能的 DOI / PMID / arXiv ID

\* 原始文本



\### Step 4: 多源检索与真实性判断



通过多个外部数据源查询并验证该 reference 是否真实存在。



建议检索源包括：



\* OpenAlex

\* Crossref

\* Semantic Scholar

\* PubMed / NCBI

\* 可选 arXiv

\* 可选 DOI resolver



\### Step 5: 候选合并与排序



将不同来源的结果合并，进行候选排序，决定最可信主记录。



\### Step 6: 字段补全



利用多源信息补全统一字段。



\### Step 7: 统一映射到 JSON schema



将最终结果转成统一的 `CitationRecord`。



\### Step 8: 格式渲染与导出



导出为：



\* JSON

\* JSONL

\* Markdown

\* BibTeX

\* RIS

\* 可选 plain text citation list



\### Step 9: 生成总结报告



输出 `.md` 报告，统计成功、失败、缺失字段、冲突字段等。



\---



\## 5. 多源检索策略



\### 5.1 设计原则



多源检索的目的不是简单“多查几个 API”，而是：



\* 提高命中率

\* 增强对会议论文的支持

\* 增强对期刊论文的支持

\* 减少单源误判

\* 显式保留不确定性



\### 5.2 推荐优先级



\#### 第一层：通用主检索源



\* \*\*OpenAlex\*\*



&#x20; \* 用于根据标题查 work

&#x20; \* 适合作为第一层召回源

&#x20; \* 对期刊与会议都有不错覆盖



\#### 第二层：元数据核验与格式化支持



\* \*\*Crossref\*\*



&#x20; \* 用于 DOI 关联和 metadata 核验

&#x20; \* 用于补充卷期页、publisher、container title 等字段

&#x20; \* 用于主流 citation 样式渲染参考



\#### 第三层：领域增强



\* \*\*Semantic Scholar\*\*



&#x20; \* 对计算机、AI、会议论文支持较好

\* \*\*PubMed\*\*



&#x20; \* 对生物医学论文支持较好



\#### 第四层：特例支持



\* \*\*arXiv\*\*



&#x20; \* 用于预印本支持

\* 可选未来扩展：



&#x20; \* DBLP

&#x20; \* Unpaywall

&#x20; \* Europe PMC



\### 5.3 检索路由原则



\#### 如果输入中已经包含 DOI



优先直接走 DOI 查询：



1\. Crossref

2\. OpenAlex

3\. 其他补充源



\#### 如果输入中是 PMID



优先走 PubMed。



\#### 如果输入中疑似是 arXiv ID



优先走 arXiv。



\#### 如果只有标题或半残缺 reference



走标题检索：



1\. OpenAlex

2\. Semantic Scholar

3\. Crossref title query

4\. PubMed title query



\---



\## 6. reference 真实性判断



这是项目的核心能力之一。



\### 6.1 真实性判断目标



给定一条 reference，系统要判断它属于哪类：



1\. \*\*verified\*\*



&#x20;  \* 高置信度真实存在

2\. \*\*likely\_real\*\*



&#x20;  \* 大概率真实，但部分字段不完整或存在轻微冲突

3\. \*\*uncertain\*\*



&#x20;  \* 可能真实，但当前证据不足

4\. \*\*unverified\*\*



&#x20;  \* 未能验证

5\. \*\*likely\_fake\_or\_invalid\*\*



&#x20;  \* 高概率伪造、格式错乱或不存在



\### 6.2 判断依据



判断时综合以下特征：



\* title 是否高相似匹配

\* author 是否部分或大部分重合

\* year 是否一致或接近

\* venue 是否匹配

\* DOI 是否有效

\* 是否在多个独立来源中出现

\* 文献类型是否合理

\* 页码、卷期等信息是否自洽



\### 6.3 真实性判断策略



优先使用\*\*规则 + 结构化打分\*\*。

LLM 只作为辅助判断和解释工具，不作为唯一真相来源。



例如可以设计一个 score：



\* title match score

\* author overlap score

\* year consistency score

\* venue similarity score

\* identifier confidence

\* source agreement count



然后基于 score 输出真实性等级。



\---



\## 7. 会议论文与期刊论文支持策略



\### 7.1 会议论文支持原则



会议论文经常存在以下问题：



\* venue 名称缩写不统一

\* proceedings title 和 conference short name 混用

\* DOI 缺失

\* publisher 信息不完整

\* pages 不完整

\* workshop / abstract / poster 混杂



因此系统必须特别重视会议论文支持。



\### 7.2 建议做法



1\. 对 `type` 做显式分类：



&#x20;  \* `journal-article`

&#x20;  \* `conference-paper`

&#x20;  \* `conference-abstract`

&#x20;  \* `preprint`

&#x20;  \* `book-chapter`

&#x20;  \* `thesis`

&#x20;  \* `unknown`



2\. 使用 OpenAlex + Semantic Scholar 作为会议论文增强组合



3\. 当 venue 缩写和全称不一致时：



&#x20;  \* 保留原始值

&#x20;  \* 归一化映射到 `venue\_normalized`

&#x20;  \* 记录来源和冲突



4\. 在报告中明确标记：



&#x20;  \* 会议论文匹配是否主要依赖 Semantic Scholar

&#x20;  \* 哪些字段缺失



\### 7.3 期刊论文支持原则



期刊论文一般更规整，但也可能出现：



\* online first

\* article number 替代页码

\* 同名预印本与正式版并存

\* ISSN / volume / issue 缺失



系统应允许：



\* `pages` 与 `article\_number` 并存

\* `published\_online` 与 `published\_print` 分开表示

\* DOI 优先作为锚点



\---



\## 8. 统一 JSON Schema 设计



下面是建议的核心 schema。



```json

{

&#x20; "record\_id": "uuid",

&#x20; "input\_index": 1,

&#x20; "raw\_reference": "original raw text",

&#x20; "input\_format": "txt|md|raw\_text",

&#x20; "parsed\_reference": {

&#x20;   "raw\_title\_guess": null,

&#x20;   "raw\_authors\_guess": \[],

&#x20;   "raw\_year\_guess": null,

&#x20;   "raw\_venue\_guess": null,

&#x20;   "raw\_doi\_guess": null,

&#x20;   "raw\_pmid\_guess": null,

&#x20;   "raw\_arxiv\_id\_guess": null

&#x20; },

&#x20; "verification": {

&#x20;   "status": "verified|likely\_real|uncertain|unverified|likely\_fake\_or\_invalid",

&#x20;   "confidence": 0.0,

&#x20;   "reason\_summary": "human readable explanation",

&#x20;   "source\_agreement\_count": 0,

&#x20;   "matched\_sources": \[]

&#x20; },

&#x20; "canonical": {

&#x20;   "title": null,

&#x20;   "normalized\_title": null,

&#x20;   "authors": \[

&#x20;     {

&#x20;       "given": null,

&#x20;       "family": null,

&#x20;       "full": null,

&#x20;       "orcid": null

&#x20;     }

&#x20;   ],

&#x20;   "year": null,

&#x20;   "month": null,

&#x20;   "day": null,

&#x20;   "type": "journal-article|conference-paper|conference-abstract|preprint|book-chapter|thesis|unknown",

&#x20;   "venue": null,

&#x20;   "venue\_normalized": null,

&#x20;   "publisher": null,

&#x20;   "volume": null,

&#x20;   "issue": null,

&#x20;   "pages": null,

&#x20;   "article\_number": null,

&#x20;   "doi": null,

&#x20;   "pmid": null,

&#x20;   "arxiv\_id": null,

&#x20;   "url": null,

&#x20;   "abstract": null,

&#x20;   "language": null

&#x20; },

&#x20; "source\_records": {

&#x20;   "openalex": null,

&#x20;   "crossref": null,

&#x20;   "semantic\_scholar": null,

&#x20;   "pubmed": null,

&#x20;   "arxiv": null

&#x20; },

&#x20; "source\_ids": {

&#x20;   "openalex\_id": null,

&#x20;   "crossref\_doi": null,

&#x20;   "semantic\_scholar\_paper\_id": null,

&#x20;   "pubmed\_pmid": null,

&#x20;   "arxiv\_id": null

&#x20; },

&#x20; "quality": {

&#x20;   "missing\_fields": \[],

&#x20;   "conflicting\_fields": {},

&#x20;   "inferred\_fields": \[],

&#x20;   "warnings": \[]

&#x20; },

&#x20; "rendered": {

&#x20;   "bibtex": null,

&#x20;   "ris": null,

&#x20;   "apa": null,

&#x20;   "ieee": null,

&#x20;   "gbt7714": null,

&#x20;   "custom\_formats": {}

&#x20; },

&#x20; "debug": {

&#x20;   "query\_trace": \[],

&#x20;   "match\_candidates": \[],

&#x20;   "selected\_candidate\_reason": null

&#x20; }

}

```



\---



\## 9. 导出物设计



项目最终至少输出以下文件。



\### 9.1 `records.json`



完整结构化结果数组。



用途：



\* 程序主输出

\* 后续再次渲染

\* 调试

\* 二次处理



\### 9.2 `records.jsonl`



每行一个 `CitationRecord`。



用途：



\* 批处理

\* 数据管线

\* LLM 或 agent 的逐条处理



\### 9.3 `citations.md`



给人看的简洁结果，包含：



\* 原始 reference

\* 校验状态

\* 标准化 title

\* 主要字段

\* 渲染后的常见 citation 格式

\* missing fields



\### 9.4 `export.bib`



BibTeX 导出。



\### 9.5 `export.ris`



RIS 导出。



\### 9.6 `report.md`



总结报告，必须包含：



\* 处理总数

\* verified 数量

\* likely\_real 数量

\* uncertain 数量

\* unverified 数量

\* likely\_fake\_or\_invalid 数量

\* 常见缺失字段统计

\* 各数据源命中统计

\* 各数据源贡献统计

\* 冲突字段统计

\* 导出文件清单

\* 错误日志摘要



\---



\## 10. 总结报告 `report.md` 的建议结构



```md

\# Citation Processing Report



\## 1. Overview

\- Total input references: N

\- Successfully processed: N

\- Verified: N

\- Likely real: N

\- Uncertain: N

\- Unverified: N

\- Likely fake or invalid: N



\## 2. Input Summary

\- Input source: xxx

\- Input format: txt / md / raw text



\## 3. Source Usage

\- OpenAlex hits: N

\- Crossref hits: N

\- Semantic Scholar hits: N

\- PubMed hits: N

\- arXiv hits: N



\## 4. Missing Fields Summary

\- pages: N

\- doi: N

\- venue: N

\- issue: N

\- volume: N

\- publisher: N



\## 5. Conflict Summary

\- year conflicts: N

\- venue conflicts: N

\- author order conflicts: N



\## 6. Invalid / Unverified References

\- item 3: ...

\- item 8: ...



\## 7. Output Files

\- records.json

\- records.jsonl

\- citations.md

\- export.bib

\- export.ris

\- report.md

```



\---



\## 11. 项目结构设计



建议工程结构如下：



```text

citation\_skill/

├── README.md

├── SKILL.md

├── pyproject.toml

├── requirements.txt

├── .env.example

├── settings.example.toml

├── settings.local.toml

├── citation\_skill/

│   ├── \_\_init\_\_.py

│   ├── main.py

│   ├── cli.py

│   ├── settings.py

│   ├── logging.py

│   ├── constants.py

│   ├── types.py

│   ├── models/

│   │   ├── \_\_init\_\_.py

│   │   ├── citation\_record.py

│   │   ├── provider\_models.py

│   │   └── report\_models.py

│   ├── ingest/

│   │   ├── \_\_init\_\_.py

│   │   ├── reader.py

│   │   ├── splitter.py

│   │   ├── markdown\_parser.py

│   │   └── text\_normalizer.py

│   ├── parse/

│   │   ├── \_\_init\_\_.py

│   │   ├── heuristic\_parser.py

│   │   ├── identifier\_extractor.py

│   │   └── reference\_guess.py

│   ├── providers/

│   │   ├── \_\_init\_\_.py

│   │   ├── base.py

│   │   ├── openalex.py

│   │   ├── crossref.py

│   │   ├── semanticscholar.py

│   │   ├── pubmed.py

│   │   └── arxiv.py

│   ├── match/

│   │   ├── \_\_init\_\_.py

│   │   ├── scoring.py

│   │   ├── ranker.py

│   │   ├── verifier.py

│   │   └── merger.py

│   ├── normalize/

│   │   ├── \_\_init\_\_.py

│   │   ├── canonicalizer.py

│   │   ├── venue\_normalizer.py

│   │   └── author\_normalizer.py

│   ├── render/

│   │   ├── \_\_init\_\_.py

│   │   ├── bibtex.py

│   │   ├── ris.py

│   │   ├── markdown.py

│   │   ├── citation\_styles.py

│   │   └── custom\_template.py

│   ├── report/

│   │   ├── \_\_init\_\_.py

│   │   ├── builder.py

│   │   └── statistics.py

│   ├── cache/

│   │   ├── \_\_init\_\_.py

│   │   ├── memory\_cache.py

│   │   └── file\_cache.py

│   └── utils/

│       ├── \_\_init\_\_.py

│       ├── strings.py

│       ├── similarity.py

│       ├── dates.py

│       └── ids.py

├── templates/

│   ├── citation/

│   │   ├── apa.j2

│   │   ├── ieee.j2

│   │   ├── gbt7714.j2

│   │   └── plain.j2

│   └── reports/

│       └── report.md.j2

├── tests/

│   ├── test\_ingest.py

│   ├── test\_parse.py

│   ├── test\_match.py

│   ├── test\_normalize.py

│   ├── test\_render.py

│   ├── test\_report.py

│   └── fixtures/

│       ├── sample\_refs.txt

│       ├── sample\_refs.md

│       └── provider\_responses/

└── docs/

&#x20;   ├── architecture.md

&#x20;   ├── schema.md

&#x20;   ├── provider\_strategy.md

&#x20;   └── examples.md

```



\---



\## 12. 各模块职责说明



\### `ingest/`



负责输入读取和 reference 拆分。



需要解决的问题：



\* `.txt` 和 `.md` 读取

\* markdown list 清洗

\* 多行 reference 合并

\* 编号去除

\* 空行逻辑

\* reference 边界判断



\### `parse/`



负责从 raw reference 中提取可能的线索。



例如：



\* DOI

\* PMID

\* arXiv ID

\* title 候选

\* year 候选

\* authors 候选

\* venue 候选



这一步允许不完全准确，重点是为后续检索提供 query seeds。



\### `providers/`



负责对接所有外部 API。



要求：



\* 每个 provider 独立

\* 有统一 base interface

\* 支持超时、重试、限流

\* 返回 provider 自己的 raw model

\* 不在 provider 层做最终 canonical mapping



\### `match/`



负责多源候选匹配与真实性判断。



包括：



\* 候选打分

\* source agreement 判断

\* 多来源结果排序

\* 主结果选择

\* verification status 输出



\### `normalize/`



负责统一字段映射。



这里要解决：



\* 作者名格式统一

\* venue 统一

\* type 映射

\* 日期统一

\* 空字段、article number、pages 区分



\### `render/`



负责导出格式生成。



包括：



\* BibTeX

\* RIS

\* Markdown citation

\* 主流格式模板

\* 自定义格式模板



\### `report/`



负责汇总统计和 `.md` 报告生成。



\### `cache/`



负责 API 查询缓存。



\---



\## 13. Settings 设计



你已经说了，这个项目是你自己使用，因此允许在 settings 文件中硬编码 API key。

所以本项目采用如下配置方案：



\### 13.1 配置文件



使用本地配置文件，例如：



\* `settings.local.toml`



示例结构：



```toml

\[app]

log\_level = "INFO"

enable\_cache = true

cache\_dir = ".cache"

max\_candidates\_per\_provider = 5



\[providers.openalex]

enabled = true

api\_key = "YOUR\_OPENALEX\_KEY"



\[providers.crossref]

enabled = true

mailto = "your\_email@example.com"



\[providers.semantic\_scholar]

enabled = true

api\_key = "YOUR\_S2\_API\_KEY"



\[providers.pubmed]

enabled = true

api\_key = "YOUR\_NCBI\_API\_KEY"



\[providers.arxiv]

enabled = true



\[network]

timeout\_seconds = 20

max\_retries = 3

retry\_backoff\_seconds = 1.5

```



\### 13.2 说明



\* `settings.local.toml` 可以被 git ignore

\* `settings.example.toml` 提供模板

\* 对于你个人使用，允许直接写 key

\* 代码中统一通过 `settings.py` 读取，不允许业务代码散落读取环境变量



\---



\## 14. templates 设计



\### 14.1 预置 templates



对于常见格式，在构建阶段就预置模板，不要等运行时临时联网找。



预置内容至少包括：



\* APA

\* IEEE

\* GB/T 7714

\* plain citation

\* report markdown template



\### 14.2 自定义格式



如果未来需要支持用户提供特殊格式要求，则：



1\. 用户给自然语言说明

2\. LLM 将说明翻译成内部 template config

3\. 本地模板引擎渲染



注意：

\*\*LLM 负责生成模板规则，不负责直接逐条瞎编最终引用文本。\*\*



\---



\## 15. CLI 设计建议



建议提供一个 CLI 入口，例如：



```bash

python -m citation\_skill.cli process refs.txt --out-dir outputs/

```



或者：



```bash

citation-skill process refs.md --out-dir outputs/

```



建议支持参数：



\* `input\_path`

\* `out\_dir`

\* `input\_format`

\* `providers`

\* `style`

\* `max\_candidates`

\* `report\_only`

\* `debug`



例如：



```bash

citation-skill process refs.md \\

&#x20; --out-dir outputs \\

&#x20; --style apa \\

&#x20; --style ieee \\

&#x20; --style gbt7714 \\

&#x20; --debug

```



\---



\## 16. Skill 行为要求



如果这个项目被封装为 skill，则 skill 需要做到：



1\. 接收文件或文本输入

2\. 自动判断输入格式

3\. 拆分 reference

4\. 多源检索

5\. 输出结构化结果

6\. 输出导出文件

7\. 输出总结报告

8\. 明确标记失败项与不确定项



\### Skill 不能做的事



\* 不能在没有证据时虚构 DOI

\* 不能在没有证据时伪造页码、卷期

\* 不能把不确定命中伪装成 verified

\* 不能让 LLM 成为唯一事实来源



\---



\## 17. LLM 在项目中的角色



LLM 在本项目中是辅助组件，不是权威数据库。



\### 17.1 LLM 适合做的事情



1\. 输入格式理解

2\. reference 边界辅助判断

3\. 从脏文本中猜测 title 候选

4\. 多候选结果解释

5\. 自定义格式要求转模板规则

6\. 对报告进行自然语言总结



\### 17.2 LLM 不适合做的事情



1\. 直接凭空生成完整引用作为事实

2\. 直接杜撰 DOI

3\. 在没有证据时补 pages、volume、issue

4\. 替代 provider API 作为数据源



\### 17.3 推荐架构



优先用：



\* 规则

\* 正则

\* 结构化打分

\* API 结果



只有在这些不足时，再用 LLM 做解释、补助手段和模板转换。



\---



\## 18. 候选打分建议



候选匹配建议使用组合打分。

可定义如下维度：



\* `title\_similarity`

\* `author\_overlap`

\* `year\_consistency`

\* `venue\_similarity`

\* `identifier\_match`

\* `source\_agreement\_bonus`

\* `type\_match`



总分示意：



```text

score =

&#x20; 0.40 \* title\_similarity +

&#x20; 0.20 \* author\_overlap +

&#x20; 0.10 \* year\_consistency +

&#x20; 0.10 \* venue\_similarity +

&#x20; 0.15 \* identifier\_match +

&#x20; 0.05 \* source\_agreement\_bonus

```



根据 score 决定：



\* 是否 verified

\* 是否 likely\_real

\* 是否 uncertain



\---



\## 19. 缓存策略



为了减少重复 API 调用，需要缓存。



建议缓存内容：



\* provider 请求结果

\* title query 结果

\* DOI query 结果

\* PMID query 结果



建议两层缓存：



1\. memory cache

2\. file cache



文件缓存目录例如 `.cache/`.



缓存 key 可基于：



\* provider

\* query type

\* normalized query

\* request params hash



\---



\## 20. 错误处理要求



系统必须容忍：



\* 单个 provider 超时

\* 某个 provider 返回 429

\* API key 缺失

\* 某个 provider 暂时不可用

\* 单条 reference 完全无法解析



要求：



\* 不能因为一条失败导致全批次中断

\* 需要记录 per-item 错误

\* 需要在 report 中显示错误摘要



\---



\## 21. 测试要求



至少包含以下测试：



\### 21.1 输入测试



\* txt 读取

\* md 读取

\* 多行 reference 拆分

\* 编号去除



\### 21.2 解析测试



\* DOI 提取

\* PMID 提取

\* arXiv ID 提取

\* title guess



\### 21.3 provider 测试



\* mock provider response

\* retry

\* timeout handling



\### 21.4 匹配测试



\* 正确候选优先

\* 低质量候选降级

\* 会议论文匹配

\* 期刊论文匹配



\### 21.5 导出测试



\* JSON schema

\* BibTeX 输出

\* RIS 输出

\* Markdown 输出



\### 21.6 报告测试



\* missing fields 统计

\* invalid references 统计

\* source usage 统计



\---



\## 22. 推荐开发阶段



\### Phase 1: 基础工程骨架



\* 项目结构

\* settings

\* models

\* ingest

\* CLI



\### Phase 2: 基础 provider 接入



\* OpenAlex

\* Crossref

\* PubMed

\* Semantic Scholar



\### Phase 3: 匹配与真实性判断



\* scoring

\* verifier

\* merger



\### Phase 4: 导出系统



\* JSON

\* JSONL

\* BibTeX

\* RIS

\* Markdown

\* report



\### Phase 5: LLM 增强



\* dirty reference parsing

\* candidate explanation

\* custom format template generation



\---



\## 23. 给 Codex 的明确实现要求



下面这段可以原样给 Codex：



\---



\### 给 Codex 的执行要求



你需要实现一个 Python 项目，用于处理参考文献列表并进行真实性验证、信息补全、统一结构化和多格式导出。



在开始写代码之前，你必须先向用户确认代码格式偏好，包括但不限于：



\* Python 版本

\* 是否使用 pydantic

\* 是否使用 pytest

\* 是否使用 ruff / black

\* CLI 框架偏好

\* 同步还是异步



如果用户没有额外要求，采用默认方案：



\* Python 3.11+

\* pydantic

\* pytest

\* ruff + black

\* typer

\* 同步优先



然后按以下要求实现：



1\. 支持输入 `.txt`、`.md` 和直接文本

2\. 将输入逐条拆分为 reference

3\. 从每条 reference 中提取 query seeds

4\. 使用多个 provider 进行查询和真实性验证

5\. provider 至少包括：



&#x20;  \* OpenAlex

&#x20;  \* Crossref

&#x20;  \* Semantic Scholar

&#x20;  \* PubMed

6\. 对会议论文和期刊论文都要有良好支持

7\. 将最终结果统一映射到一个明确的 JSON schema

8\. 输出至少以下文件：



&#x20;  \* records.json

&#x20;  \* records.jsonl

&#x20;  \* citations.md

&#x20;  \* export.bib

&#x20;  \* export.ris

&#x20;  \* report.md

9\. 报告中必须包含 missing\_fields、冲突字段统计、失败项总结

10\. 使用 `settings.local.toml` 读取 API keys，允许硬编码个人 key

11\. 常见 citation templates 在仓库中预置，不在运行时联网拉取

12\. LLM 只能做辅助解析、解释、模板转换，不能作为唯一事实来源

13\. 对于不确定匹配，必须显式标记为 uncertain 或 unverified，而不是伪装为 verified

14\. 项目要有清晰模块划分、测试和可扩展架构



开发时先输出：



\* 你理解的项目结构

\* 第一阶段要创建的文件列表

\* 需要用户确认的代码风格问题



\---



\## 24. 我对这份项目方案的补充建议





