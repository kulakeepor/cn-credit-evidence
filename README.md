# 企业信用查询与盖章材料

用官网查询结果制作 A4 横向彩色 PDF，或逐项检查已有材料。覆盖签约媒体认证常用的第 5–12 项，支持 Windows 和 macOS。

## 直接发给 AI 助手

复制下面这段给你的 Agent。首次使用可以先试运行，无需提供企业或个人资料。

~~~text
请从 https://github.com/kulakeepor/cn-credit-evidence 安装并使用 cn-credit-evidence。
技能目录为 skills/cn-credit-evidence，请一并读取 SKILL.md、references 和 scripts。
如果当前客户端不能安装，请读取仓库根目录 prompt.txt，在本次对话按它执行。
先列出第 5–12 项的查询对象和网站，说明能否操作官网、截取图片、生成 PDF。
此次只试运行，不提交任何查询。
~~~

需要实际办理时，填写方括号里的内容再发送。

~~~text
使用 cn-credit-evidence，为【企业全称】查询第 5–12 项。
统一社会信用代码【填写或待核】，法定代表人【姓名】。
请核对主体，保留官网彩色截图，整理为 A4 横向 PDF，逐页检查并列出缺项。
遇到登录和身份证号输入时，请停在对应官网，由我本人操作。导出前遮盖证件号。
~~~

## 按客户端选择入口

| 客户端 | 使用方法 |
| --- | --- |
| Codex | 将[技能目录地址](https://github.com/kulakeepor/cn-credit-evidence/tree/main/skills/cn-credit-evidence)交给 `$skill-installer`。安装后在新会话中输入 `$cn-credit-evidence`。 |
| Claude Code | 使用下方命令，或将 [cn-credit-evidence 文件夹](skills/cn-credit-evidence)复制到 `~/.claude/skills/`。新会话输入 `/cn-credit-evidence`。 |
| 腾讯 WorkBuddy | 在「技能 → 添加技能 → 上传技能」选择[技能 ZIP](https://github.com/kulakeepor/cn-credit-evidence/releases/latest/download/cn-credit-evidence.zip)。 |
| 豆包或其他助手 | 客户端有上传技能入口时可试用同一个技能 ZIP。无法安装时直接读取[完整通用指令](https://raw.githubusercontent.com/kulakeepor/cn-credit-evidence/main/prompt.txt)，无法打开链接时将文本粘贴进对话。 |

使用 Node.js 和 [Skills CLI](https://github.com/vercel-labs/skills) 时，选择对应的一条命令。执行前请检查来源和安装范围。

~~~sh
npx skills add kulakeepor/cn-credit-evidence --skill cn-credit-evidence -a claude-code -g
npx skills add kulakeepor/cn-credit-evidence --skill cn-credit-evidence -a codex -g
~~~

[Windows 和 Mac 完整工具包](https://github.com/kulakeepor/cn-credit-evidence/releases/latest/download/windows-mac.zip) · [两页安装说明](https://github.com/kulakeepor/cn-credit-evidence/releases/latest/download/quickstart.pdf) · [常用指令](examples.txt) · [本地排版](local-print.txt)

## 能做什么

- **第 5–7 项**　核对企业登记、主要人员、发起人、年报股东及出资，分别查询经营异常和严重违法失信名单。
- **第 8–10 项**　核对政府采购严重违法失信行为记录、企业与法定代表人的失信被执行人记录、企业重大税收违法失信主体记录。
- **第 11–12 项**　分别查询企业的单位行贿罪文书和法定代表人的行贿罪文书，保留当事人、案由及检索篇数。

[技能入口](skills/cn-credit-evidence/SKILL.md) · [查询与验收表](skills/cn-credit-evidence/references/checklist.md) · [截图命名和排版要求](skills/cn-credit-evidence/references/print.md)

## 使用边界

自动查询取决于客户端网页能力、官网可用性及本人授权。没有浏览器时，可在本机完成查询后提供脱敏图片。排版脚本只处理已整理的 PNG，标准模板为 18 张图片、12 页，清单不同时按实际材料调整。登录失败、验证码未通过、空白页面和同名记录都需要人工核实。仅以查询当时的公开信息为准。

**不要在公开仓库、议题或讨论中上传真实业务材料、身份证号码、验证码、登录凭据或查询截图。** 不要把工作文件放在技能仓库内。只在经授权的官网填写个人信息，交付前检查输入框和结果行两处遮盖。
