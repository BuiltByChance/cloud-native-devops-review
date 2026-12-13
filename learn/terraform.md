# Terraform 读懂一份 main.tf，先预览再应用

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-iac/README.md)　·　[独立练习](../practice/05-iac/README.md#try-c0502)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[基础设施即代码](iac.md)

你要把 `copies` 从 2 改成 3。先练习回答四件事。配置允许这个数吗？和上一次相比哪里变了？什么时候才会真的写入？怎样把结果交给下一步？

Terraform 用配置描述资源。**资源**是工具管理的对象。**提供程序**（provider）负责跟具体系统交互。真实项目可能管理虚拟机，这里只使用 Terraform 自带的 `terraform_data` 存一组练习数据。整个实验没有云账号、云端机器或付费服务。

## 1　先读一个完整的短文件

准备 Terraform 1.4 以上的 1.x，在全新的空练习目录新建 `main.tf`。别在已有工程里试，这些命令会读取当前目录中的 Terraform 文件和状态。先写下面的最小版本。

```hcl
variable "copies" {
  type    = number
  default = 2
}

resource "terraform_data" "shelf" {
  input = {
    app_name   = "shelf"
    app_copies = var.copies
  }
}

output "desired" {
  value = terraform_data.shelf.output
}
```

这种配置写法叫 HCL。读的时候区分外层块和里面的赋值。

- `variable "copies" { ... }` 声明一个叫 copies 的输入。引号中的名字用来标识这个块。`type = number` 要求一个数，`default = 2` 表示没另外传值时用 2。number 本身也允许小数。
- `resource` 后紧跟两个标签。第一个是资源类型，第二个是我们起的本地名。合起来 `terraform_data.shelf` 才能指到这个资源。
- `input = { ... }` 的花括号这次是一个对象，里面有两个字段。`"shelf"` 直接表示文字，`var.copies` 沿着变量名取值。若写成 `"var.copies"`，就变成 10 个字符的文字。
- `output "desired"` 给要导出的结果起名。`terraform_data.shelf.output` 中最后一段是该资源应用后得到的属性。引用还让工具知道先准备哪份数据。输出块在这里不会写应用文件。

## 2　停在计划这一步

在刚才的目录里，用 Bash 逐条执行。若命令找不到，先按[官方安装说明](https://developer.hashicorp.com/terraform/install)装好，重新打开终端，用 `terraform version` 确认。

```bash
terraform init -input=false
terraform validate
terraform plan -out=first.tfplan
terraform show first.tfplan
```

`init` 为当前目录做准备，`-input=false` 禁止交互式询问。`validate` 检查配置能否被理解，不负责验证你能否在云端创建某台机器。`plan` 比较目标和已知情况，`-out` 把计划保存为文件。`show` 展开它给人看。

第一次应找到 `1 to add`，表示打算新增一个 terraform_data 对象，数量 2 是这个对象里的数据。若看到 `known after apply`，说明某些输出值会在执行后才能确定。此时还没有把对象建好。

## 3　写入后再查

只在确认计划中仅有这个练习对象时继续。应用保存的计划通常不会再问一次。

```bash
terraform apply first.tfplan
terraform output -json desired
terraform state list
terraform plan -detailed-exitcode
echo $?
```

输出中找 `"app_copies":2` 和 `"app_name":"shelf"`。`state list` 会列出 `terraform_data.shelf`。**状态**在这里负责把配置中的地址跟已管理对象对应起来。默认本地状态通常存在 `terraform.tfstate`，切勿手改。计划与状态文件可能含敏感信息，不要提交到公开仓库。

最后一行显示上一条命令的退出码。此处应为 0，表示没有差异。对带 `-detailed-exitcode` 的 plan 而言，2 表示有差异，1 才是错误。

## 4　只改一次参数，盯住三个时间点

```bash
terraform plan -var=copies=3 -out=second.tfplan -detailed-exitcode
echo $?
terraform output -json desired
terraform show second.tfplan
terraform apply second.tfplan
terraform output -json desired
terraform plan
```

计划完退出码是 2，但第一次 output 仍读到 2 份。审查并应用第二份计划后，output 才出现 3。最后一条为什么又想改？`-var` 只给那份计划传了值，文件里的默认值仍然是 2。希望保持 3，可修改练习文件的 default，再计划确认没有变更。

## 5　读懂配套工程给输入加的限制

切换到完整实作时另用全新目录，使用它原有的 main.tf。它还输出 `app_port`，下一篇 Ansible 会检查这个值。找到以下表达式。

```hcl
var.copies >= 1 && var.copies <= 5 && floor(var.copies) == var.copies
```

`&&` 要求左右同时为真，`==` 比较是否相等。`floor` 向下取整。输入 2.5 时前两项通过，最后一项是 `2 == 2.5`，失败。完整工程里运行 `terraform plan -var=copies=2.5` 应看到校验消息。短版本中没有这个限制。

<details>
<summary>练习　把完整工程的上限改到 8，哪些输入应该通过？还要核对哪里？</summary>

把上限比较改成 `<= 8`，同步更新错误提示。1、5、8 应能计划，0、8.5、9 应失败。再单独测 2.5，确认整数约束仍然生效。检查下一步 render.yaml，里面也有限制 5 的断言，若不一起修改，整个流程仍会中断。

</details>

[变量](https://developer.hashicorp.com/terraform/language/values/variables)　·　[内置资源](https://developer.hashicorp.com/terraform/language/resources/terraform-data)　·　[读懂 plan 的退出码](https://developer.hashicorp.com/terraform/cli/commands/plan)

## 换个情况，自己判断

在本地 Terraform 练习中将 copies 从 2 改成 3，只执行 plan 看到变更。已经创建第三台云服务器了吗？

- **A**　还没有，但只要读取 output 就会自动执行部署
- **B**　没有，plan 预览变化，本例资源本身也只保存练习数据
- **C**　已经创建，所有叫 copies 的字段都会被识别成云主机数量

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 即便接着应用这里的 terraform&#95;data，也只是更新对应的状态与输出。创建机器需要实际的资源定义和提供程序。

**如果你选了 A**　output 用于展示已有输出，不会把待执行的计划应用到目标系统。

**如果你选了 C**　本地字段名由作者取名。资源类型和配置决定实际管理的对象。

</details>

---

**继续动手**　[Terraform 计划一次变更，Ansible 把它写成应用配置](../practice/05-iac/README.md)　·　[独立完成一道变式](../practice/05-iac/README.md#try-c0502)

**原始资料**　[developer.hashicorp.com · 1](https://developer.hashicorp.com/terraform/intro)　·　[developer.hashicorp.com · 2](https://developer.hashicorp.com/terraform/language/state)

[← 基础设施即代码](iac.md)　·　[专题目录](README.md)　·　[Ansible →](ansible.md)
