# 08　让团队装到可预期的依赖

[← 上一章](07-git.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-08)　·　[动手实验 →](../lab/README.md)

> 代码没有变化，为什么同事新装的项目却可能多出一个包或出现不同的行为？

<a id="term-01"></a>

## 依赖管理（Dependency Management）

**第一次学**　[依赖管理，别人发来的项目为什么不能直接运行](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/dependency-management.md)

**边做边看**　[18.05　从一行彩色书名追查七个 npm 包](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#learn-c0801)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#try-c0801)

依赖管理负责声明项目需要哪些外部组件、允许哪些版本、怎样解析间接依赖并重建安装结果。清单表达需求，包管理器计算实际依赖关系。

**例子**　在 npm 项目里用 `package.json` 声明运行时库和测试工具，安装后用 `npm ls --all` 查看依赖树，比较升级前后具体改变了哪些包。

**辨析**　只把能跑的依赖目录复制给同事，很难追溯引入原因和升级过程。清单、锁文件及适用的运行时版本应能一起复查。

**合上笔记想一想**　为什么仅保存一份本机能运行的依赖目录，不利于复现和升级？

原始资料　[maven.apache.org](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html) · [docs.npmjs.com](https://docs.npmjs.com/cli/v11/commands/npm-ls/)

<a id="term-02"></a>

## 第三方库（Third-party Library）

**第一次学**　[第三方库，把书名格式化和终端着色分开](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/third-party-library.md)

**边做边看**　[18.05　从一行彩色书名追查七个 npm 包](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#learn-c0802)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#try-c0802)

第三方库是由项目之外的维护者提供、供程序调用的可复用代码。一个包可以分发库，也可以只是命令行工具。选用时要核对公开接口、运行环境和维护状况。

**例子**　导出报表时借助 CSV 库处理引号和换行，应用负责准备数据。用含逗号、引号和换行的输入测试输出，验证库的行为符合业务预期。

**辨析**　复用库能省去实现细节，升级时仍要验证边界输入。把调用集中到少量模块，有利于后续替换。

**合上笔记想一想**　依赖库已有自己的测试，应用为什么仍要验证含换行的 CSV 字段？

原始资料　[docs.npmjs.com](https://docs.npmjs.com/about-packages-and-modules/) · [GitHub Docs](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-graph)

<a id="term-03"></a>

## 直接依赖与传递依赖（Direct / Transitive Dependencies）

**第一次学**　[直接依赖与传递依赖，只写两个名字为什么装来七个包](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/transitive-dependencies.md)

**边做边看**　[18.05　从一行彩色书名追查七个 npm 包](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#learn-c0803)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#try-c0803)

项目自己声明的组件是直接依赖，由这些组件继续引入的包是传递依赖。依赖关系构成有向图，同一个包可能经由多条路径被引入。

**例子**　应用只声明 A 和 C，两者都依赖 B。用 `npm explain B` 可追踪 B 的来源。移除 A 后，C 仍可能让 B 留在依赖树中。

**辨析**　若应用开始直接调用 B，就应把它声明为自己的直接依赖。依靠当前安装布局偶然可用，升级其他库后容易失效。

**合上笔记想一想**　项目清单没有 B，为什么删掉 A 之后依赖树里还看得到 B？

原始资料　[GitHub Docs](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-graph) · [docs.npmjs.com](https://docs.npmjs.com/cli/v11/commands/npm-explain/)

<a id="term-04"></a>

## 运行时依赖与开发依赖（dependencies / devDependencies）

**第一次学**　[运行依赖与开发依赖，为什么能启动却跑不了测试](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/production-dev-dependencies.md)

**边做边看**　[18.05　从一行彩色书名追查七个 npm 包](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#learn-c0804)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#try-c0804)

在 npm 应用中，运行阶段需要的包通常放入 `dependencies`，仅构建、测试或检查代码时使用的包通常列入 `devDependencies`。

**例子**　Node.js 服务启动时要导入的解析库应随生产部署安装。只用于测试的断言工具可以在构建环境安装，最终运行环境可省略。

**辨析**　构建机若过早省略开发依赖，编译器或测试框架可能找不到。先确定在哪个阶段执行构建，再决定各阶段安装范围。

**合上笔记想一想**　同一个项目在生产机能运行，为什么构建机只安装运行时依赖却可能失败？

原始资料　[docs.npmjs.com · 1](https://docs.npmjs.com/specifying-dependencies-and-devdependencies-in-a-package-json-file/) · [docs.npmjs.com · 2](https://docs.npmjs.com/cli/v11/commands/npm-ci/)

<a id="term-05"></a>

## 语义化版本与版本范围（SemVer）

**第一次学**　[语义化版本，^ 和 ~ 让哪些更新进得来](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/semver.md)

**边做边看**　[18.05　从一行彩色书名追查七个 npm 包](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#learn-c0805)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#try-c0805)

语义化版本通过主版本、次版本和修订号表达公开接口的兼容性变化。npm 的范围语法进一步规定安装时允许选择哪些版本。

**例子**　对正式发布版本，`^1.2.3` 允许从 1.2.3 起到 2.0.0 之前的版本，而 `^0.2.3` 的上界是 0.3.0，且不包含上界。

**辨析**　初始开发阶段的 0.x 接口可能变化很快。版本号表达维护者的兼容性承诺，升级前仍应读变更记录并运行测试。

**合上笔记想一想**　为什么 `^1.2.3` 接受 1.3.0，而 `^0.2.3` 不接受 0.3.0？

原始资料　[semver.org](https://semver.org/lang/zh-CN/) · [npm/node-semver](https://github.com/npm/node-semver)

<a id="term-06"></a>

## 锁文件（Lockfile）

**第一次学**　[锁文件，清单允许多个版本，另一台电脑怎样拿到这一次的组合](https://github.com/BuiltByChance/git-cicd-practice/blob/main/learn/lockfile.md)

**边做边看**　[18.05　从一行彩色书名追查七个 npm 包](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#learn-c0806)　·　[独立练习与参考解法](https://github.com/BuiltByChance/git-cicd-practice/blob/main/practice/05-deps/README.md#try-c0806)

npm 的 `package-lock.json` 记录实际解析出的依赖树，包括直接和间接包的具体版本等信息。将它与清单一起提交，团队就能审阅版本变化并复现安装。

**例子**　若清单允许 1.x，锁文件已选 1.3.0，后来发布 1.4.0，符合清单的旧锁仍可让 `npm ci` 按 1.3.0 安装。清单与锁冲突时该命令报错。

**辨析**　锁文件无法固定全部环境。要进一步降低差异，还应核对 Node.js 和 npm 版本、影响依赖树的安装选项以及目标平台。

**合上笔记想一想**　清单里已写版本范围，为什么仍需提交锁文件，又为什么不能只靠锁文件？

原始资料　[docs.npmjs.com · 1](https://docs.npmjs.com/cli/v11/configuring-npm/package-lock-json/) · [docs.npmjs.com · 2](https://docs.npmjs.com/cli/v11/commands/npm-ci/)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

画出应用依赖 A、A 再依赖 B 的关系。假设清单允许 A 的 1.x 版本，锁文件记录 A 1.3.0 和 B 2.0.1。把清单改为要求 A 2.x 却保留旧锁文件，`npm ci` 应报错。复查新版本兼容性，更新锁文件并审阅 A、B 的变化，再执行干净安装和测试。

</details>

[← 上一章](07-git.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-08)　·　[动手实验 →](../lab/README.md)
