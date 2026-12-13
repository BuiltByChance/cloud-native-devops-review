# 05　怎样追查一次上线后的延迟突增

[← 上一章](04-delivery.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-05)　·　[下一章 →](06-edge.md)

> 版本没有变、用户却说系统突然变慢，怎样通过配置、指标和日志把范围缩小？

<a id="term-01"></a>

## 基础设施即代码（IaC）

**第一次学**　[基础设施即代码，从「请再开一份」改成可检查的变更](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/iac.md)

**边做边看**　[16.05　Terraform 计划一次变更，Ansible 把它写成应用配置](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/05-iac/README.md#learn-c0501)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/05-iac/README.md#try-c0501)

将环境资源和配置写成可版本化、可检查、可重复执行的定义，利用自动化减少手工配置差异，并让变更有可追溯的依据。

**例子**　网络、实例和负载均衡配置一起评审。重建测试环境时复用同一套定义，显式传入容量、区域等差异。

**辨析**　手工改动线上资源会产生漂移。配置管理还需保护凭据、状态文件和执行权限，避免敏感值进入公开仓库。

**合上笔记想一想**　线上临时扩大实例规格后，为什么还要回到配置代码里处理这次变化？

原始资料　[developer.hashicorp.com](https://developer.hashicorp.com/terraform/intro)

<a id="term-02"></a>

## Terraform

**第一次学**　[Terraform 读懂一份 main.tf，先预览再应用](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/terraform.md)

**边做边看**　[16.05　Terraform 计划一次变更，Ansible 把它写成应用配置](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/05-iac/README.md#learn-c0502)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/05-iac/README.md#try-c0502)

通过提供程序调用资源 API，用状态将配置地址与实际对象关联。plan 计算拟议变更，apply 执行经确认的变更。

**例子**　把实例数量从 2 改为 3，先查计划是否只新增一台。若计划要求替换数据库，应暂停并核对引起替换的属性。

**辨析**　计划只反映计算时的条件。状态可能包含敏感内容，团队协作时需要安全的存储、访问控制和并发协调。

**合上笔记想一想**　配置只改了一个值，为什么还要审阅计划里是更新还是替换？

原始资料　[developer.hashicorp.com · 1](https://developer.hashicorp.com/terraform/intro) · [developer.hashicorp.com · 2](https://developer.hashicorp.com/terraform/language/state)

<a id="term-03"></a>

## Ansible

**第一次学**　[Ansible 把三个值写进文件，为什么第二次没有改动](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/ansible.md)

**边做边看**　[16.05　Terraform 计划一次变更，Ansible 把它写成应用配置](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/05-iac/README.md#learn-c0503)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/05-iac/README.md#try-c0503)

用 inventory 组织目标主机，以 playbook 编排任务，通过模块把软件包、文件或服务调整到目标状态。许多模块支持幂等操作。

**例子**　将一份站点配置分发到三台机器。让文件变化时才触发 handler 重载服务，第二次用相同输入执行通常无需再次重载。

**辨析**　直接用 shell 追加文本可能重复写入。幂等性取决于任务实现，应选择有目标状态语义的模块并验证第二次结果。

**合上笔记想一想**　为什么同一份 playbook 连续执行两次是有用的测试？

原始资料　[docs.ansible.com · 1](https://docs.ansible.com/ansible/latest/getting_started/introduction.html) · [docs.ansible.com · 2](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)

<a id="term-04"></a>

## 监控（Monitoring）

**第一次学**　[监控，从四次查书中数出一次失败和一次等待](https://github.com/BuiltByChance/observability-practice/blob/main/learn/monitoring.md)

**边做边看**　[17.01　从四次书目请求看出错误、慢响应和抓取中断](https://github.com/BuiltByChance/observability-practice/blob/main/practice/01-metrics/README.md#learn-c0504)　·　[独立练习与参考解法](https://github.com/BuiltByChance/observability-practice/blob/main/practice/01-metrics/README.md#try-c0504)

持续收集并检查系统行为，围绕已知风险设置指标、阈值与告警。关注用户是否能完成操作，以及故障持续多久。

**例子**　观察查询成功率和延迟分位数，设置最小流量及持续时间，避免极少量请求导致比例剧烈波动。

**辨析**　平均延迟可能掩盖少数特别慢的请求。告警应说明影响与响应动作，避免同一原因触发大量重复通知。

**合上笔记想一想**　平均响应很快但仍有人等待数秒，还应查看什么？

原始资料　[sre.google](https://sre.google/sre-book/monitoring-distributed-systems/)

<a id="term-05"></a>

## 可观测性（Observability）

**第一次学**　[可观测性，查出最慢的请求和失败的请求是不是同一次](https://github.com/BuiltByChance/observability-practice/blob/main/learn/observability.md)

**边做边看**　[17.01　从四次书目请求看出错误、慢响应和抓取中断](https://github.com/BuiltByChance/observability-practice/blob/main/practice/01-metrics/README.md#learn-c0505)　·　[独立练习与参考解法](https://github.com/BuiltByChance/observability-practice/blob/main/practice/01-metrics/README.md#try-c0505)

通过系统对外产生的信号推断内部行为。指标展示范围，日志记录事件细节，追踪连接同一次请求经过的服务和耗时。

**例子**　指标提示详情页变慢，追踪显示库存调用占大部分时间，再沿 trace ID 查那次库存查询的日志和版本信息。

**辨析**　仅采集大量日志未必能串起一次请求。需要关联上下文、合理采样、统一时间和敏感信息处理。

**合上笔记想一想**　怎样从全站延迟升高追到某一次具体的下游调用？

原始资料　[opentelemetry.io](https://opentelemetry.io/docs/concepts/observability-primer/)

<a id="term-06"></a>

## Prometheus

**第一次学**　[Prometheus 从一行数字写到能区分两种故障的查询](https://github.com/BuiltByChance/observability-practice/blob/main/learn/prometheus.md)

**边做边看**　[17.01　从四次书目请求看出错误、慢响应和抓取中断](https://github.com/BuiltByChance/observability-practice/blob/main/practice/01-metrics/README.md#learn-c0506)　·　[独立练习与参考解法](https://github.com/BuiltByChance/observability-practice/blob/main/practice/01-metrics/README.md#try-c0506)

按指标名和标签组织时间序列，常通过定期抓取端点采样，使用 PromQL 查询、聚合与生成告警规则。

**例子**　对计数器用 `sum(rate(http_requests_total[5m]))` 得到近期平均每秒请求数。按服务分组能比较不同服务的吞吐。

**辨析**　原始累计数不表示当前速率。避免把用户 ID 或请求 ID 等高基数值放进标签，逐请求细节可放日志或追踪。

**合上笔记想一想**　为什么不把每次请求的唯一编号都设成指标标签？

原始资料　[prometheus.io · 1](https://prometheus.io/docs/introduction/overview/) · [prometheus.io · 2](https://prometheus.io/docs/practices/naming/)

<a id="term-07"></a>

## Grafana

**第一次学**　[Grafana 做一张查书仪表盘，读懂 25% 和 420 毫秒](https://github.com/BuiltByChance/observability-practice/blob/main/learn/grafana.md)

**边做边看**　[17.02　Grafana 把错误比例、延迟和采集状态放在同一屏](https://github.com/BuiltByChance/observability-practice/blob/main/practice/02-grafana/README.md#learn-c0507)　·　[独立练习与参考解法](https://github.com/BuiltByChance/observability-practice/blob/main/practice/02-grafana/README.md#try-c0507)

用数据源查询、面板和仪表盘组织指标、日志等视图，可通过变量和统一时间范围对照多个维度的变化。

**例子**　同一面板组展示入口流量、5xx 比例和响应耗时，再按集群筛选，对照发布注释定位开始异常的时间。

**辨析**　面板空白可能是时间窗口、筛选器、权限或采集问题。先查看原始查询结果，再判断系统是否没有流量。

**合上笔记想一想**　仪表盘突然没有曲线，能否直接断定服务停止？

原始资料　[grafana.com](https://grafana.com/docs/grafana/latest/fundamentals/dashboards-overview/)

<a id="term-08"></a>

## 日志聚合（Log Aggregation）

**第一次学**　[日志聚合，先从两份文件找齐一个请求的线索](https://github.com/BuiltByChance/observability-practice/blob/main/learn/log-aggregation.md)

**边做边看**　[17.03　ELK 把散落日志变成能按请求编号调查的索引](https://github.com/BuiltByChance/observability-practice/blob/main/practice/03-elk/README.md#learn-c0508)　·　[独立练习与参考解法](https://github.com/BuiltByChance/observability-practice/blob/main/practice/03-elk/README.md#try-c0508)

从不同主机与容器集中收集事件，统一字段、时间和来源，再存入可查询的系统。查询不再依赖原始机器一直存在。

**例子**　每条日志保存服务名、实例标识、请求标识和时间。旧 Pod 已被替换，仍可跨副本还原故障时发生的事件。

**辨析**　要设置保留周期、脱敏和访问范围。采集积压时还要比较事件时间与入库时间。

**合上笔记想一想**　容器删除后为什么仍能查到它之前输出的错误？

原始资料　[Kubernetes 文档](https://kubernetes.io/docs/concepts/cluster-administration/logging/)

<a id="term-09"></a>

## ELK Stack

**第一次学**　[ELK 让一条日志经过采集、检索、界面三个环节](https://github.com/BuiltByChance/observability-practice/blob/main/learn/elk-stack.md)

**边做边看**　[17.03　ELK 把散落日志变成能按请求编号调查的索引](https://github.com/BuiltByChance/observability-practice/blob/main/practice/03-elk/README.md#learn-c0509)　·　[独立练习与参考解法](https://github.com/BuiltByChance/observability-practice/blob/main/practice/03-elk/README.md#try-c0509)

经典组合包括 Elasticsearch、Logstash、Kibana。常见流向为 Logstash 接入和处理事件，Elasticsearch 存储索引，Kibana 查询展示。

**例子**　将访问记录按规则解析成路径、耗时和状态码，索引后在 Kibana 统计最近一小时最常返回 502 的路径。

**辨析**　ELK 的缩写顺序与数据流不一致。遇到面板没数据，要沿采集、处理、写入、查询逐段核对。

**合上笔记想一想**　一条原始日志从接收到可查询，通常依次经过哪三个角色？

原始资料　[elastic.co](https://www.elastic.co/docs/get-started/the-stack)

<a id="term-10"></a>

## Elasticsearch 日志索引

**第一次学**　[Elasticsearch 日志索引，先定字段，再找最慢和失败](https://github.com/BuiltByChance/observability-practice/blob/main/learn/elasticsearch-logs.md)

**边做边看**　[17.03　ELK 把散落日志变成能按请求编号调查的索引](https://github.com/BuiltByChance/observability-practice/blob/main/practice/03-elk/README.md#learn-c0510)　·　[独立练习与参考解法](https://github.com/BuiltByChance/observability-practice/blob/main/practice/03-elk/README.md#try-c0510)

把结构化事件作为文档建立索引，字段映射决定可执行的搜索、排序与聚合方式。时间序列日志也可组织为数据流。

**例子**　将耗时保存为数字、路径标识保存为 keyword、消息保存为 text。这样既能聚合路径，也能检索错误描述。

**辨析**　过多动态字段会增加映射与资源成本。把用户输入的任意键直接扩为新字段前要评估规模。

**合上笔记想一想**　日志耗时被采集成带 ms 后缀的普通文本，为什么难以直接计算平均值？

原始资料　[elastic.co](https://www.elastic.co/docs/manage-data/data-store/mapping)

<a id="term-11"></a>

## Logstash

**第一次学**　[Logstash 把一行文本洗成能入库的事件](https://github.com/BuiltByChance/observability-practice/blob/main/learn/logstash.md)

**边做边看**　[17.03　ELK 把散落日志变成能按请求编号调查的索引](https://github.com/BuiltByChance/observability-practice/blob/main/practice/03-elk/README.md#learn-c0511)　·　[独立练习与参考解法](https://github.com/BuiltByChance/observability-practice/blob/main/practice/03-elk/README.md#try-c0511)

事件管道通常由输入、过滤和输出组成，可从多种来源读取日志，提取字段、转换类型并发送到目标系统。

**例子**　把一行访问日志里的耗时提取成数字，把时间统一到标准时间字段，再发送到 Elasticsearch 供区间查询。

**辨析**　上游格式变化可能导致解析失败。应为失败事件保留可排查路径并监测积压，避免错误数据静默消失。

**合上笔记想一想**　服务新增日志字段后，索引里开始缺少耗时，应优先检查哪一步？

原始资料　[elastic.co](https://www.elastic.co/docs/reference/logstash)

<a id="term-12"></a>

## Kibana

**第一次学**　[Kibana 用三次筛选核对一次“慢且失败”的猜测](https://github.com/BuiltByChance/observability-practice/blob/main/learn/kibana.md)

**边做边看**　[17.03　ELK 把散落日志变成能按请求编号调查的索引](https://github.com/BuiltByChance/observability-practice/blob/main/practice/03-elk/README.md#learn-c0512)　·　[独立练习与参考解法](https://github.com/BuiltByChance/observability-practice/blob/main/practice/03-elk/README.md#try-c0512)

面向 Elasticsearch 数据的探索、分析与可视化界面，可在 Discover 核对原始文档，再用仪表盘把查询组织为可复用视图。

**例子**　用时间范围和服务名筛出异常事件，检查单条记录后按路径聚合计数，保存为值班面板。

**辨析**　面板筛选条件会改变所见结果。首先核对数据视图、时间字段和范围，避免把筛选遗漏当成采集丢失。

**合上笔记想一想**　索引写入正常，为什么 Kibana 仍可能查不到昨晚的错误？

原始资料　[elastic.co · 1](https://www.elastic.co/docs/explore-analyze/dashboards) · [elastic.co · 2](https://www.elastic.co/docs/explore-analyze/discover)

<a id="term-13"></a>

## EFK Stack

**第一次学**　[EFK 把读完一份文件换成持续接收新行](https://github.com/BuiltByChance/observability-practice/blob/main/learn/efk-stack.md)

**边做边看**　[17.04　EFK 追踪新增行，区分读取位置和写入确认](https://github.com/BuiltByChance/observability-practice/blob/main/practice/04-fluentd/README.md#learn-c0513)　·　[独立练习与参考解法](https://github.com/BuiltByChance/observability-practice/blob/main/practice/04-fluentd/README.md#try-c0513)

由 Elasticsearch、Fluentd、Kibana 组成的日志方案。Fluentd 常部署在节点侧，采集并丰富容器日志，再交给 Elasticsearch。

**例子**　每个节点运行采集器，补上命名空间和 Pod 名称。值班者在 Kibana 按命名空间过滤故障记录。

**辨析**　替换采集器要校验字段结构、解析规则、缓冲与重试语义。旧仪表盘可能依赖原有字段。

**合上笔记想一想**　从 ELK 切到 EFK，保留了哪两项，哪段配置需要重点检查？

原始资料　[docs.fluentd.org](https://docs.fluentd.org/container-deployment/kubernetes)

<a id="term-14"></a>

## Fluentd

**第一次学**　[Fluentd 追踪一条追加的日志，分清读到和送达](https://github.com/BuiltByChance/observability-practice/blob/main/learn/fluentd.md)

**边做边看**　[17.04　EFK 追踪新增行，区分读取位置和写入确认](https://github.com/BuiltByChance/observability-practice/blob/main/practice/04-fluentd/README.md#learn-c0514)　·　[独立练习与参考解法](https://github.com/BuiltByChance/observability-practice/blob/main/practice/04-fluentd/README.md#try-c0514)

通过输入、过滤、标签路由、缓冲和输出插件组织事件流，常用于统一多个日志来源并转发到不同目的地。

**例子**　给入口和应用日志打不同标签，入口日志补充节点信息，应用日志解析 JSON，再分别发送到目标索引。

**辨析**　缓冲能吸收短时波动，仍有容量上限。下游长期不可用要观察重试次数、积压与磁盘占用。

**合上笔记想一想**　为什么有本地缓冲仍需监控日志发送失败？

原始资料　[docs.fluentd.org · 1](https://docs.fluentd.org/) · [docs.fluentd.org · 2](https://docs.fluentd.org/configuration/buffer-section)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

设最近五分钟共 1000 次请求，其中 30 次 5xx，错误率为 3%。在仪表盘标出配置更新时间，按服务和版本分组比较，再按时间及请求标识查日志。若只在一个新节点集中出错，对照其配置与目标配置并复测。

</details>

[← 上一章](04-delivery.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-05)　·　[下一章 →](06-edge.md)
