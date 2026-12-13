# 07　从文件版本到 Git 协作

[← 上一章](06-edge.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-07)　·　[下一章 →](08-deps.md)

> 断网时能先保存几个可回退的版本吗？同事在远端看见这些版本还需要哪一步？

<a id="term-01"></a>

## 版本控制系统（VCS，Version Control System）

**第一次学**　[版本控制，到底要记住文件的哪几件事](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/version-control.md)

**边做边看**　[18.01　改一行书名，再找回改动前的原文](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/01-local/README.md#learn-c0701)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/01-local/README.md#try-c0701)

VCS 保存文件随时间变化的历史，让人能比较版本、追踪改动并恢复旧内容。记录单元可以是单个文件修订，也可以是项目的一次提交。

**例子**　某次发布后页面标题出错，先比较两个发布版本的差异，再查引入标题修改的提交，就能确定需要修复的范围。

**辨析**　历史只包含工具记录过的状态。尚未纳入版本控制的本地草稿，换一台机器从仓库取回时可能缺失。

**合上笔记想一想**　为什么能查出标题是谁改的，却找不回同目录下一份从未提交的草稿？

原始资料　[Pro Git](https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control)

<a id="term-02"></a>

## 本地版本控制（Local VCS）

**第一次学**　[本地版本控制，工作文件消失后还能找回哪一版](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/local-vcs.md)

**边做边看**　[18.01　改一行书名，再找回改动前的原文](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/01-local/README.md#learn-c0702)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/01-local/README.md#try-c0702)

本地版本控制把文件的多次修订组织在本机历史库中，使用修订标识取回某一版，适合单人跟踪配置文件或文稿的演变。

**例子**　一份配置文件已改过十次，可以按记录取回第五版，与当前文件逐行比较，省去维护十份靠文件名区分的副本。

**辨析**　若历史库与工作文件只放在同一块磁盘，设备故障可能让两者同时丢失，仍需独立备份。

**合上笔记想一想**　拥有完整的本地修订历史，为什么还要另做备份？

原始资料　[Pro Git](https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control)

<a id="term-03"></a>

## SCCS（Source Code Control System）

**第一次学**　[SCCS 在改书名以前登记编辑，在改完以后交回修订](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/sccs.md)

**边做边看**　[18.01　改一行书名，再找回改动前的原文](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/01-local/README.md#learn-c0703)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/01-local/README.md#try-c0703)

SCCS 将单个文件的演变保存在历史文件中，以增量记录修改，用 SID 标识修订。`get` 可取出特定版本，`delta` 可把编辑结果记入历史。

**例子**　若 `s.notes` 中已有 SID 为 1.2 和 1.3 的修订，可用 `get -r1.2 s.notes` 取出 1.2 版工作文件做对照。

**辨析**　SID 属于具体历史文件。两个文件都出现 1.2，不能据此认定它们是在同一次项目发布中一起变更的。

**合上笔记想一想**　怎样理解两个不同 SCCS 文件都具有修订号 1.2？

原始资料　[docs.oracle.com · 1](https://docs.oracle.com/cd/E26505_01/html/816-5165/sccs-get-1.html) · [docs.oracle.com · 2](https://docs.oracle.com/cd/E26505_01/html/816-5165/sccs-delta-1.html)

<a id="term-04"></a>

## RCS（Revision Control System）

**第一次学**　[RCS 一份存档、一个工作文件和一把编辑锁](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/rcs.md)

**边做边看**　[18.01　改一行书名，再找回改动前的原文](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/01-local/README.md#learn-c0704)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/01-local/README.md#try-c0704)

RCS 以文件为单位保存修订历史，常见归档名以 `,v` 结尾。`co` 检出工作文件，`ci` 签入新修订，严格锁定模式可协调针对同一修订的修改。

**例子**　使用严格锁定时，甲执行 `co -l config` 锁定并取出修订，乙仍可读取已有版本，但想基于同一修订签入需要先解决锁的归属。

**辨析**　锁协调的是修订的编辑与签入，通常无需阻止其他人查阅历史。多份文件之间仍要单独协调发布版本。

**合上笔记想一想**　甲已锁定某个修订，乙是否还能读取它？锁主要约束哪一步？

原始资料　[gnu.org](https://www.gnu.org/software/rcs/manual/rcs.html)

<a id="term-05"></a>

## 集中式版本控制（CVCS，Centralized VCS）

**第一次学**　[集中式版本控制，作者提交了，校对为什么还看不到](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/centralized-vcs.md)

**边做边看**　[18.02　让作者和校对通过同一个中央仓库交换改动](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/02-central/README.md#learn-c0705)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/02-central/README.md#try-c0705)

团队共享一个权威版本库，各自在工作副本编辑，通过更新取得其他人的修改，通过提交把自己的更改写入中央历史。CVS 和 Subversion 是常见例子。

**例子**　中央服务器暂时不可达时，已有工作副本的开发者可以继续编辑和本地测试。恢复连接后，再同步修改并提交。

**辨析**　中央库承担团队历史的保存，普通工作副本通常只含其中一部分。需对中央库单独制定备份和恢复方案。

**合上笔记想一想**　一台开发机仍有项目文件，为什么未必能依靠它恢复中央库全部历史？

原始资料　[Pro Git](https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control)

<a id="term-06"></a>

## CVS（Concurrent Versions System）

**第一次学**　[CVS 一个中央仓库、两份工作副本和一张发行标签](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/cvs.md)

**边做边看**　[18.02　让作者和校对通过同一个中央仓库交换改动](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/02-central/README.md#learn-c0706)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/02-central/README.md#try-c0706)

CVS 允许多名开发者分别检出工作副本、并行编辑，再通过更新合并仓库中的修改。它为文件分别维护修订号，可使用标签标出一组发布版本。

**例子**　甲改文档首段并提交，乙改末段后执行 `cvs update`。若两处改动互不重叠，工具通常能把首段合并进乙的副本。

**辨析**　若两人重写同一行，更新可能留下冲突，需要人工确认预期内容，再测试和提交。

**合上笔记想一想**　同样执行更新，为什么有时自动合并，有时必须人工选择？

原始资料　[gnu.org](https://www.gnu.org/software/trans-coord/manual/cvs/html_node/index.html)

<a id="term-07"></a>

## Apache Subversion（SVN）

**第一次学**　[SVN 用一个修订号交付两份文件，再解决一次过期提交](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/subversion.md)

**边做边看**　[18.02　让作者和校对通过同一个中央仓库交换改动](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/02-central/README.md#learn-c0707)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/02-central/README.md#try-c0707)

SVN 使用集中式版本库，成功提交后整个版本库树形成一个新修订号。一次提交涉及多个文件时，这些改动作为一组被接受或拒绝。

**例子**　在修订 41 的基础上，只改一份说明并成功提交得到修订 42。查看修订 42 的整棵树仍能找到未改动的源文件。

**辨析**　仓库修订号标识整体状态。工作副本还可能混合多个修订，某一文件最后改动的编号也可能早于 42。

**合上笔记想一想**　仓库已到修订 42，为什么源文件最后修改仍可能显示 37？

原始资料　[svnbook.red-bean.com](https://svnbook.red-bean.com/en/1.8/svn.basic.in-action.html)

<a id="term-08"></a>

## 分布式版本控制（DVCS，Distributed VCS）

**第一次学**　[分布式版本控制，两个人都能离线提交，下一次见面会怎样](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/distributed-vcs.md)

**边做边看**　[18.03　从 Linux 内核协作史理解克隆、本地提交与拉取](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/03-bitkeeper/README.md#learn-c0708)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/03-bitkeeper/README.md#try-c0708)

分布式版本控制允许多个仓库各自形成历史，再通过仓库间同步交换提交。常规完整克隆在本地保留历史，许多操作无需连接远端。

**例子**　出差时离线完成三次本地提交、比较差异，联网后再获取同事提交并整合，最后把自己的分支推送到共享仓库。

**辨析**　团队可以约定一个共同远端。浅克隆会限制获取的历史深度，也不能直接视作完整的历史备份。

**合上笔记想一想**　团队只使用一个公共远端，为何工作方式仍属于分布式？

原始资料　[Pro Git · 1](https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control) · [Pro Git · 2](https://git-scm.com/docs/git-clone)

<a id="term-09"></a>

## BitKeeper

**第一次学**　[BitKeeper 为什么改了文件还要再记录一个变更集](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/bitkeeper.md)

**边做边看**　[18.03　从 Linux 内核协作史理解克隆、本地提交与拉取](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/03-bitkeeper/README.md#learn-c0709)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/03-bitkeeper/README.md#try-c0709)

BitKeeper 是分布式版本控制工具，以变更集组织修改，支持克隆仓库并通过推拉交换变更。Linux 内核项目从 2002 年开始用它协调开发。

**例子**　开发者在自己的克隆中完成修改并形成变更集，再向协作者推送。接收方可以整合一组相互关联的改动。

**辨析**　内核早期使用的是当时的专有版本，后来 BitKeeper 以开源许可发布。回顾 Git 的起源要区分两个时间点。

**合上笔记想一想**　为什么可以同时说 BitKeeper 曾是专有软件、后来又以开源方式提供？

原始资料　[bitkeeper.org](https://www.bitkeeper.org/) · [Pro Git](https://git-scm.com/book/en/v2/Getting-Started-A-Short-History-of-Git)

<a id="term-10"></a>

## Linus Torvalds

**第一次学**　[Linus Torvalds 和 Git，为什么内核协作会需要另一种工作方式](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/linus-torvalds.md)

**边做边看**　[18.03　从 Linux 内核协作史理解克隆、本地提交与拉取](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/03-bitkeeper/README.md#learn-c0710)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/03-bitkeeper/README.md#try-c0710)

Linus Torvalds 是 Linux 的发起者。2005 年 Linux 内核社区与 BitKeeper 的合作发生变化，他发起 Git 开发，希望支撑大型项目快速、分布式的并行协作。

**例子**　多个子系统维护者可以分别维护开发分支，再把一系列提交交给上游整合。这种协作需求有助于理解 Git 为什么重视分支与合并。

**辨析**　2002 年内核项目开始用 BitKeeper，2005 年才启动 Git。GitHub 则是围绕 Git 仓库提供协作服务的平台。

**合上笔记想一想**　哪项协作需求促使内核开发者重视便捷的分支与历史整合？

原始资料　[Pro Git](https://git-scm.com/book/en/v2/Getting-Started-A-Short-History-of-Git) · [GitHub Docs](https://docs.github.com/en/get-started/start-your-journey/what-is-github)

<a id="term-11"></a>

## Git

**第一次学**　[Git 一次 add 到底存了什么，为什么提交后还有改动](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/git.md)

**边做边看**　[18.04　解决一次 Git 同行冲突，再由独立克隆验收](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/04-git/README.md#learn-c0711)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/04-git/README.md#try-c0711)

Git 以快照组织历史。工作区是正在编辑的文件，暂存区记录下次普通提交将使用的内容，本地仓库保存提交及其关联对象。

**例子**　把标题改成 A 后执行 `git add README.md`，再改成 B 并运行普通的 `git commit`。提交中是 A，工作区仍是 B。

**辨析**　执行 `git add` 后的新编辑不会自动进入暂存区。提交前可用 `git diff --cached` 核对准备记录的改动。

**合上笔记想一想**　同一个文件为何会同时显示已暂存修改和未暂存修改？

原始资料　[Pro Git · 1](https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F) · [Pro Git · 2](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository)

<a id="term-12"></a>

## 分支（Branch）

**第一次学**　[Git 分支，把版次和编号合到一起，亲手解决同一行冲突](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/branches.md)

**边做边看**　[18.04　解决一次 Git 同行冲突，再由独立克隆验收](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/04-git/README.md#learn-c0712)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/04-git/README.md#try-c0712)

Git 本地分支是指向提交的可移动引用。通常 `HEAD` 指向当前分支，在这个分支上创建提交时，分支前进到新提交。

**例子**　从 `main` 创建并切换到 `draft`，两者起初指向同一个提交。在 `draft` 上提交一次，再看 `git log --oneline --decorate --all`，两个名字已指向不同提交。

**辨析**　只执行 `git branch draft` 会创建引用，但仍停留在原分支。要同时创建并切换可用 `git switch -c draft`。

**合上笔记想一想**　明明创建了新分支，提交后为什么可能仍是 `main` 前进？

原始资料　[Pro Git](https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell)

<a id="term-13"></a>

## 代码托管平台与 GitHub

**第一次学**　[GitHub 从本地提交到别人能评审的改动](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/github.md)

**边做边看**　[18.04　解决一次 Git 同行冲突，再由独立克隆验收](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/04-git/README.md#learn-c0713)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/04-git/README.md#try-c0713)

GitHub 托管 Git 仓库，并围绕分支提供拉取请求（Pull Request）、评审和问题跟踪。团队可以通过拉取请求讨论差异，检查完成后再合并到目标分支。

**例子**　本地提交后，推送主题分支到 GitHub，再从该分支向 `main` 开拉取请求。评审者能看见改动，合并之前主分支仍保持原状。

**辨析**　提交、推送、合并是三个独立动作。若同事看不到修改，先确认是否已推送，以及对方查看的是哪个仓库和分支。

**合上笔记想一想**　本地已经提交且远端分支已更新，为什么主分支首页仍没有变化？

原始资料　[GitHub Docs · 1](https://docs.github.com/en/get-started/start-your-journey/what-is-github) · [GitHub Docs · 2](https://docs.github.com/en/get-started/using-github/github-flow)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

在已有一次提交的本地练习仓库中，从 `main` 执行 `git switch -c notes`。编辑并暂存 README 后再补一行，对比 `git diff --cached` 和 `git diff`。前者显示首次编辑，后者只显示新增一行。执行普通提交后，`notes` 前进，`main` 不动，最后一行还留在工作区。

</details>

[← 上一章](06-edge.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-07)　·　[下一章 →](08-deps.md)
