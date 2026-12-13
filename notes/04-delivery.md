# 04　从提交代码到生产上线

[← 上一章](03-orchestration.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-04)　·　[下一章 →](05-operations.md)

> 同一份构建产物已经通过测试，为什么有些团队仍然需要一次人工放行？

<a id="term-01"></a>

## DevOps

**第一次学**　[DevOps 一行书名从提交到读者看见，中间谁来负责](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/devops.md)

**边做边看**　[18.06　只构建一次，把验过的页面送到两个目录](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#learn-c0401)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#try-c0401)

开发、运维等角色共同承担交付和运行结果，通过自动化、测量、反馈与协作缩短从修改到验证的时间。

**例子**　上线后查询延迟升高，开发与运维一起用版本标记找出变化，先回滚恢复，再把漏掉的性能场景加入日常检查。

**辨析**　买一套流水线工具无法自动建立共同责任。需要明确值守、回退条件、反馈渠道和改进负责人。

**合上笔记想一想**　一次线上故障如何转化为下一轮发布前的检查？

原始资料　[AWS](https://aws.amazon.com/devops/what-is-devops/)

<a id="term-02"></a>

## 筒仓效应（Silo Effect）

**第一次学**　[筒仓效应，为什么每一组都说成功，页面仍是旧的](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/silos.md)

**边做边看**　[18.06　只构建一次，把验过的页面送到两个目录](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#learn-c0402)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#try-c0402)

团队按职能独立优化、信息与责任停留在边界内，容易把问题推迟到移交环节才暴露，增加等待和反复沟通。

**例子**　开发只交压缩包，运维上线才发现新增配置没有记录。可在合并前共同评审配置、健康指标和回退方法。

**辨析**　保留专业分工也能减少隔阂。观察交接等待时间、部署返工与恢复耗时，比统计会议次数更有用。

**合上笔记想一想**　新增配置总在上线时才被发现，应把哪一步提前？

原始资料　[AWS](https://aws.amazon.com/devops/what-is-devops/)

<a id="term-03"></a>

## CI/CD 工具链

**第一次学**　[CI/CD 工具链，把五条命令连成一条可检查的流程](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/cicd-toolchain.md)

**边做边看**　[18.06　只构建一次，把验过的页面送到两个目录](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#learn-c0403)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#try-c0403)

把版本事件、构建、验证、制品保存和发布串联起来。CI 关注尽早集成，CD 可能指持续交付，也可能指持续部署。

**例子**　同一提交只构建一次，测试环境和生产环境按相同摘要领取产物。流水线记录每个阶段用的版本和检查结果。

**辨析**　在不同环境重复构建可能改变依赖和制品。判断流程是否可信要能从线上版本追溯到测试过的内容。

**合上笔记想一想**　为什么建议构建一次，再把同一份制品逐级推广？

原始资料　[docs.gitlab.com](https://docs.gitlab.com/ci/) · [AWS](https://aws.amazon.com/devops/continuous-delivery/)

<a id="term-04"></a>

## 持续集成（Continuous Integration / CI）

**第一次学**　[持续集成，改坏一行代码，看哪一步先把它拦住](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/continuous-integration.md)

**边做边看**　[18.06　只构建一次，把验过的页面送到两个目录](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#learn-c0404)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#try-c0404)

频繁合并小批改动，通过自动构建与测试尽早验证改动能否和主线共同工作，快速把失败反馈给提交者。

**例子**　改接口字段后触发编译、单元和契约测试，旧客户端解析失败使检查变红，开发者在合并前发现兼容问题。

**辨析**　只有定时打包且分支持续数周不合并，集成冲突会滞后。通过检查也只证明覆盖的场景成立。

**合上笔记想一想**　有自动构建但长期不合并分支，还缺少哪部分持续集成实践？

原始资料　[AWS](https://aws.amazon.com/devops/continuous-integration/)

<a id="term-05"></a>

## 持续交付（Continuous Delivery）

**第一次学**　[持续交付，先准备好一份随时可发的页面](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/continuous-delivery.md)

**边做边看**　[18.06　只构建一次，把验过的页面送到两个目录](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#learn-c0405)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#try-c0405)

自动将通过检查的变更准备到随时可发布的状态。生产上线可以由人工或业务决策触发，发布过程本身应可重复。

**例子**　制品已在预发布环境完成验证，值班人员选择低峰时段批准上线，后续部署和验证按同一流程执行。

**辨析**　人工批准与人工逐台复制文件是两回事。能随时发布要求制品、配置、验证和回滚路径都已准备好。

**合上笔记想一想**　生产仍须人工批准，为什么也能达到持续交付？

原始资料　[AWS](https://aws.amazon.com/devops/continuous-delivery/)

<a id="term-06"></a>

## 持续部署（Continuous Deployment）

**第一次学**　[持续部署，把最后一次人为点击换成能验证的放行条件](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/continuous-deployment.md)

**边做边看**　[18.06　只构建一次，把验过的页面送到两个目录](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#learn-c0406)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/06-delivery/README.md#try-c0406)

每个满足自动化质量门槛的变更都自动进入生产环境，无需逐次等待人工批准。可先灰度，再按指标扩大范围。

**例子**　小流量阶段错误率超过阈值，流水线停止推广并恢复旧版。通过后才向剩余用户部署。

**辨析**　自动部署与把功能开放给所有人可以分开。功能开关可延迟开放，但仍需可观测性与回退机制。

**合上笔记想一想**　如何做到代码自动上线，功能却暂时只对部分用户开放？

原始资料　[AWS](https://aws.amazon.com/devops/continuous-delivery/) · [docs.gitlab.com](https://docs.gitlab.com/administration/feature_flags/)

<a id="term-07"></a>

## Jenkins

**第一次学**　[Jenkins 读懂 Jenkinsfile，找到预览拿到的那份文件](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/jenkins.md)

**边做边看**　[18.07　在 Jenkins、GitLab CI/CD 和 GitHub Actions 里传同一份制品](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/07-pipelines/README.md#learn-c0407)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/07-pipelines/README.md#try-c0407)

提供可扩展的自动化任务系统。把流水线放入 Jenkinsfile，按 stage 划分过程，由 agent 提供执行步骤所需的环境。

**例子**　构建阶段生成应用包并归档，后续验证阶段领取制品，只有验证通过才允许走到发布阶段。

**辨析**　跨代理时工作目录未必共享，不能假设后续节点能看到上一阶段的本地文件。显式传递制品与参数。

**合上笔记想一想**　换一台代理构建后，为什么测试阶段可能找不到上一阶段的产物？

原始资料　[jenkins.io · 1](https://www.jenkins.io/doc/book/pipeline/) · [jenkins.io · 2](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/)

<a id="term-08"></a>

## GitLab CI/CD

**第一次学**　[GitLab CI/CD 写三个任务，让最后一个等人看完预览](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/gitlab-ci.md)

**边做边看**　[18.07　在 Jenkins、GitLab CI/CD 和 GitHub Actions 里传同一份制品](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/07-pipelines/README.md#learn-c0408)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/07-pipelines/README.md#try-c0408)

在 `.gitlab-ci.yml` 描述作业、阶段、条件和依赖。Runner 执行作业，可用 needs 指明前置作业，让独立任务提前开始。

**例子**　单元测试和静态检查并行，构建产物用 artifacts 交给集成测试，生产环境可设置手动部署作业。

**辨析**　cache 主要加速依赖复用，可能不存在。正确性依赖的构建结果应通过制品机制传递。

**合上笔记想一想**　为何不能把缓存命中当作集成测试拿到应用包的保证？

原始资料　[docs.gitlab.com · 1](https://docs.gitlab.com/ci/) · [docs.gitlab.com · 2](https://docs.gitlab.com/ci/caching/)

<a id="term-09"></a>

## GitHub Actions

**第一次学**　[GitHub Actions 从手动运行一次，到验证两个任务用的是同一份文件](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/github-actions.md)

**边做边看**　[18.07　在 Jenkins、GitLab CI/CD 和 GitHub Actions 里传同一份制品](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/07-pipelines/README.md#learn-c0409)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/07-pipelines/README.md#try-c0409)

仓库在 `.github/workflows/` 中描述工作流。事件触发运行，job 分配到 runner，每个 job 内有按序执行的步骤。

**例子**　拉取请求触发测试，构建 job 用 needs 依赖测试通过，再上传带提交标识的制品。不同 job 的工作目录需要显式衔接。

**辨析**　让发布与普通检查拥有不同权限。来自外部贡献的变更仅在受限环境中进行所需检查，避免授予部署凭据。

**合上笔记想一想**　两个 job 写在同一文件里，如何保证构建在测试成功后才开始？

原始资料　[GitHub Docs · 1](https://docs.github.com/en/actions/about-github-actions/understanding-github-actions) · [GitHub Docs · 2](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

为一次书目页面改动写下提交号、测试结果、制品摘要、预发布检查与生产放行记录。把最后一步从人工批准改为验证通过后自动发布，再说明两种流程中如何用旧摘要回滚。

</details>

[← 上一章](03-orchestration.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-04)　·　[下一章 →](05-operations.md)
