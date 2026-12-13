# 05　Terraform 计划一次变更，Ansible 把它写成应用配置

[← 上一章](../04-pouch/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-05)　·　[下一章 →](../06-serverless/README.md)

**验收目标**　能区分声明、计划、状态和实际文件，预演从 2 到 3 的变更，并证明第二次执行不再产生修改。

**实测**　Terraform 1.17.3 内置 terraform_data、Ansible Core 2.16.3 本机连接。验证计划退出码、文件前后值、处理器和重复执行。未创建云资源

<details>
<summary>本章文件 · 3 份</summary>

- [.gitignore](.gitignore)
- [main.tf](main.tf)
- [render.yaml](render.yaml)

</details>

## 决定谁负责哪份状态

<a id="learn-c0501"></a><a id="learn-c0502"></a>

**先读懂这一步**　[基础设施即代码](../../learn/iac.md)　·　[Terraform](../../learn/terraform.md)

<details>
<summary>先修回顾与原始资料 · 基础设施即代码 / Terraform</summary>

**基础设施即代码（IaC）**　将环境资源和配置写成可版本化、可检查、可重复执行的定义，利用自动化减少手工配置差异，并让变更有可追溯的依据。

[developer.hashicorp.com](https://developer.hashicorp.com/terraform/intro)　·　[独立练习](#try-c0501)

**Terraform**　通过提供程序调用资源 API，用状态将配置地址与实际对象关联。plan 计算拟议变更，apply 执行经确认的变更。

[developer.hashicorp.com · 1](https://developer.hashicorp.com/terraform/intro)　·　[developer.hashicorp.com · 2](https://developer.hashicorp.com/terraform/language/state)　·　[独立练习](#try-c0502)

</details>

基础设施即代码的一个实际约束是让变更可以审查和复现。Terraform 管理一份结构化目标配置，用内置资源记录它。Ansible 读取输出，在本机练习目录渲染文件。这里用 copies 表达目标副本数，没有调用集群，也没有真的扩容。上一章由 Kubernetes 负责实际副本，两种控制器不应无意间反复覆盖同一个字段。

准备 Linux、Terraform 1.4 以上的 1.x 和 ansible-core。在一个全新源码副本中操作，确保没有遗留 state、真实 backend 或云凭据。本章只使用 Terraform 内置资源与 Ansible 内置模块。

**[main.tf](main.tf)**

```tf
terraform {
  required_version = ">= 1.4, < 2.0"
}

variable "copies" {
  type    = number
  default = 2

  validation {
    condition     = var.copies >= 1 && var.copies <= 5 && floor(var.copies) == var.copies
    error_message = "Choose a whole number from 1 to 5."
  }
}

resource "terraform_data" "shelf" {
  input = {
    app_name   = "shelf"
    app_port   = 8080
    app_copies = var.copies
  }
}

output "desired" {
  value = terraform_data.shelf.output
}
```

```sh
terraform fmt -check
terraform init -input=false
terraform validate
terraform plan -out=first.tfplan
terraform show first.tfplan
terraform apply first.tfplan
terraform output -json desired >desired.json
cat desired.json
```

- init 为当前工作目录准备运行依赖，validate 检查配置。plan 计算变动，审查后 apply 指定的已保存计划。保存的计划可直接应用，不会再次提示，因此先看清目标。
- 预期 app_copies 为 2、app_name 为 shelf、app_port 为 8080。配置文件写的是期望值，state 记录资源身份与状态关联。真实 provider 还会查询远端对象。此处只有内置资源，不验证外部云端漂移。
- 再执行 `terraform plan -detailed-exitcode`。0 是成功且没有改动，2 是成功且有改动，1 是失败。自动化脚本要分别处理 1 与 2，不能笼统把任何非零退出码都解释为失败。

## 渲染并检查是否幂等

<a id="learn-c0503"></a>

**先读懂这一步**　[Ansible](../../learn/ansible.md)

<details>
<summary>先修回顾与原始资料 · Ansible</summary>

**Ansible**　用 inventory 组织目标主机，以 playbook 编排任务，通过模块把软件包、文件或服务调整到目标状态。许多模块支持幂等操作。

[docs.ansible.com · 1](https://docs.ansible.com/ansible/latest/getting_started/introduction.html)　·　[docs.ansible.com · 2](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)　·　[独立练习](#try-c0503)

</details>

**[render.yaml](render.yaml)**

```yaml
- name: Render the shelf practice configuration
  hosts: localhost
  connection: local
  gather_facts: false
  vars:
    target: "{{ playbook_dir }}/lab-rendered"
  tasks:
    - name: Verify the expected input
      ansible.builtin.assert:
        that:
          - app_name == "shelf"
          - app_port | int == 8080
          - app_copies | int >= 1
          - app_copies | int <= 5

    - name: Create an isolated local output directory
      ansible.builtin.file:
        path: "{{ target }}"
        state: directory
        mode: "0750"

    - name: Write application settings
      ansible.builtin.copy:
        dest: "{{ target }}/shelf.properties"
        mode: "0640"
        content: |
          app={{ app_name }}
          port={{ app_port }}
          replicas={{ app_copies }}
      notify: Report configuration change

  handlers:
    - name: Report configuration change
      ansible.builtin.debug:
        msg: "Configuration changed. A real deployment could reload the service here."
```

```sh
ansible-playbook -i localhost, -c local render.yaml -e @desired.json
cat lab-rendered/shelf.properties
ansible-playbook -i localhost, -c local render.yaml -e @desired.json
```

逗号让 localhost 成为内联清单，连接方式固定为 local。第一次目录和文件各产生一次变更，显示 changed=2。copy 内容改变时通知 handler，这里只打印消息。第二次应为 changed=0，handler 不再运行。幂等意味着对同一输入再次达到相同目标时不额外改变状态。随意写一个每次都追加一行的 shell 任务就会破坏这一性质。

## 修改一次，验证预演没有落盘

```sh
terraform plan -var=copies=3 -detailed-exitcode -out=second.tfplan
echo $?
terraform show second.tfplan
terraform apply second.tfplan
terraform output -json desired >desired.json
ansible-playbook -i localhost, -c local render.yaml -e @desired.json --check --diff
cat lab-rendered/shelf.properties
ansible-playbook -i localhost, -c local render.yaml -e @desired.json
ansible-playbook -i localhost, -c local render.yaml -e @desired.json
```

第一条的返回码应为 2。在开启 set -e 的脚本中记得显式接住。预演提示有一处变动，文件仍为 replicas=2。正式执行后到 3，重复执行 changed=0。check 模式能否准确预演取决于使用的模块。第一次若目录尚未创建，后续依赖目录的任务可能无法完整预演，所以先跑基线。

**反例**　试 `terraform plan -var=copies=0`，应因校验失败而退出 1。命令行输入的 3 只作用于那次计划，下一次不传 -var 会重新采用默认值 2。若希望稳定保留某个环境配置，应把非敏感目标存入明确选择的变量文件并纳入评审，避免只靠手工命令历史。

**收尾**　真实项目的 state、计划与导出变量可能带敏感值，不能上传。示例带有 [.gitignore](.gitignore)。真实协作还要设计状态存储、并发锁、访问权限和恢复路径。Terraform 不拥有 Ansible 生成的这个文件，不能指望 Terraform 回退时自动恢复它。将目标改回 2，重新输出并运行 playbook，才算完成一次端到端回退。

[terraform_data](https://developer.hashicorp.com/terraform/language/resources/terraform-data) · [plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [状态中的敏感数据](https://developer.hashicorp.com/terraform/language/state/sensitive-data) · [Ansible 检查模式](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html) · [Handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-c0501"></a>

### 基础设施即代码（IaC）

让 Terraform 输出实例数量，Ansible 根据它写应用配置。手动改写生成文件后再运行两者。

<details>
<summary>核对做法与结果</summary>

明确哪个工具管理哪个对象。Terraform 的输出未变时不一定能看到文件漂移，Ansible 仍可纠正内容。保存预演与第二次无改动的结果，避免两个工具争管同一文件。

[回看讲解](#learn-c0501)

</details>

<a id="try-c0502"></a>

### Terraform

对比 copies=0、2 与 3 的 Terraform 计划，怎样判断有变化、无变化与出错？

<details>
<summary>核对做法与结果</summary>

零不满足输入验证。在当前状态已应用 2 的前提下，同值计划详细退出码 0，改为 3 为 2，真实错误为 1。核对保存的计划后再应用，状态和计划文件不应公开提交。

[回看讲解](#learn-c0502)

</details>

<a id="try-c0503"></a>

### Ansible

把 app_copies 改为 3。先只看预演差异，再实际执行两轮，记录 handler 的触发。

<details>
<summary>核对做法与结果</summary>

检查 copy 任务生成的 replicas=3 及文件模式。第一次实际改动通知 handler，第二次相同输入 changed=0。预演本身不应替换正式文件，首次父目录未创建时需区分依赖限制。

[回看讲解](#learn-c0503)

</details>

---

[← 上一章](../04-pouch/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-05)　·　[下一章 →](../06-serverless/README.md)
