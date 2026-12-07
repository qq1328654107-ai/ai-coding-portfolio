# 小狐哔哔新闻生产 Skill

将真实新闻短讯制作流程整理为可复用的 Skill。完整流程见 [SKILL.md](SKILL.md)，项目背景与验证记录见[作品集案例](https://github.com/qq1328654107-ai/ai-coding-portfolio/blob/main/projects/xhbb-news-production.md)。

当前版本为 **1.1.5**。2026-12-02首条试用稿已完成网站配音、可编辑剪映工程及横竖PSD交付，并获用户验收。公开包包含最新流程规则、模板读取、任务初始化及时间表检查；本机试用的工程生成、PSD改写和配音调用脚本尚未封装为公开通用入口。

验收后由用户按[出片前手动收尾](references/manual-finishing.md)完成细节调整、声音处理（按需去除不需要的人声与原配乐）、添加音乐、马赛克及导出。

## 安装

Codex 用户复制到个人的 `~/.agents/skills/xhbb-news-production`，或项目的 `.agents/skills/xhbb-news-production`；WorkBuddy 用户复制到 `~/.workbuddy/skills/xhbb-news-production`，或工作区的 `.workbuddy/skills/xhbb-news-production`。如已有同名目录，先比较和备份，避免覆盖本地配置。安装后按客户端机制刷新发现；未刷新时可直接让助手读取该目录的 `SKILL.md`。

可用自然语言提出“小狐哔哔今天的选题是……，先备料，编辑发稿后续做”，也可显式使用 `$xhbb-news-production`。

## 本地准备

在任务上下文中配置素材根目录 `ASSET_ROOT`、参考剪映工程位置和输出根目录。`ASSET_ROOT`应包含：

- `00发布页.psd`：1080×1440竖版封面。
- `00横屏封面.psd`：1920×1080横版封面。
- `未标题-2.psd`：1080×1920透明视频边框。
- `主播音色.mp3`：主持人音色参考。
- `xhbb.mp4`：参考成片。

模板、声音、字体及媒体文件需在本地准备；仓库仅包含文本工作流和代码。生产规范与软件限制见[环境说明](references/local-environment.md)。

三个脚本使用Python。只有PSD检查脚本需要额外安装依赖：

```sh
python -m pip install -r requirements.txt
python scripts/inspect_assets.py --source "本地模板目录" --output "本地检查输出目录"
python scripts/prepare_job.py --topic "新闻选题" --root "本地任务输出根目录"
python scripts/validate_plan.py "任务目录/job.json"
```

模板检查会生成本地`template-inventory.json`和透明`video-frame.png`，不改写原PSD。若依赖安装在独立目录，可用`--deps`传给检查脚本。

初始化的`job.json`需按真实素材和制作结果补齐，刚初始化时不会通过时间表校验。正式稿与交付记录检查用`validate_plan.py job.json --final`；该检查不能证明剪映工程实际可打开，也不能代替PSD视觉和文字编辑验证。

## 目录

- `SKILL.md`：任务路由、制作规则和交付要求。
- `agents/openai.yaml`：名称、默认提示词和隐式调用设置。
- `references/production.md`：任务记录结构、分阶段制作与验收细节。
- `references/local-environment.md`：已验证的模板参数与软件兼容边界。
- `references/manual-finishing.md`：验收后由用户完成的手动后期与导出步骤。
- `references/modelscope-token.md`：用户自行创建 ModelScope 访问令牌的步骤与禁止事项。
- `scripts/`：三个可独立运行的辅助脚本。

公开版本已将本机路径改成配置说明；本机安装版可继续保留自己的路径设置。本目录不包含服务凭据，不提供未经验证的剪映加密草稿写入器。


最新流程：每条片子的素材、生成音频、成片MP4和PSD统一放入日期目录；先提交100–120字“事实＋观点”稿，用户明确确认后才调用IndexTTS。解说和视频文字直接表达观点，保留事实限定词。内容、视觉和减少返工的判断原则见 [SKILL.md](SKILL.md#内容与视觉的判断原则)，定版排版实例见 [封面参考](references/user-cover-layout.md)。

