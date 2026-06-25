# codex-skill-local

简体中文 | [English](./README.md)

`codex-skill-local` 是一个用于管理 Codex 项目级 skills 的轻量 CLI。
它的目标是把可选 skills 从全局 Codex 环境中拆出来，让每个项目只启用自己真正需要的 skills。

这个工具围绕一个“分类技能库”工作：

```text
~/skill-library/
  frontend-design/
    taste-skill/
    redesign-skill/
  diagram/
    drawio-skill/
  research/
    paper-fetch-skill/
```

任何包含 `SKILL.md` 的目录都会被识别为一个 skill。它的父目录会被当作交互选择器里的分类。

## 功能

- 通过 `<project>/.codex/skills` 管理项目级 skill
- 支持按文件夹分类的本地 skill library
- 提供终端交互式多选界面
- 支持分类级别的全选 / 全不选
- 可以重复运行选择器来编辑已有项目的 skill 配置
- 支持非交互命令，适合脚本和 dotfiles 自动化
- 自动写入 `<project>/.codex/project-skills.toml` 元数据
- 除 Python 标准库外无运行时依赖

## 安装

从本地仓库安装：

```bash
python3 -m pip install -e .
```

也可以不安装，直接从源码运行：

```bash
PYTHONPATH=src python3 -m codex_skill_local.cli --help
```

## 快速开始

创建或指定一个 skill library：

```bash
mkdir -p ~/skill-library/frontend-design
ln -s ~/.codex/skills/drawio-skill ~/skill-library/diagram/drawio-skill
```

查看 skill library：

```bash
codex-skill-local library tree
```

初始化项目并选择 skills：

```bash
cd /path/to/project
codex-skill-local init
```

用项目级 Codex home 启动 Codex：

```bash
codex-project
```

`codex-project` 是一个配套启动器，会在启动 Codex 前把 `CODEX_HOME` 指向
`<project>/.codex`。如果不使用项目级 `CODEX_HOME`，Codex 仍会从全局 home 读取 skills。

## 选择器快捷键

- `Up` / `Down`：在分类和 skill 之间移动
- `Space`：切换当前 skill；如果光标在分类行，则切换该分类下全部 skills
- `Enter`：应用当前勾选状态
- `Tab`：折叠或展开分类
- `a`：切换当前分类下全部 skills
- `s`：只显示已选 skills
- `/`：按名称、分类或描述过滤
- `q` / `Esc`：退出，不应用修改

分类行会显示当前选择进度：

```text
- [none] frontend-design (0/13)
- [some] frontend-design (4/13)
- [all] frontend-design (13/13)
```

如果想修改已有项目的配置，再次运行选择器即可。已经启用的 library skills 会默认勾选；
取消勾选某个 skill 后按 `Enter`，它会从项目中移除。

## 命令

初始化项目状态：

```bash
codex-skill-local init [project_dir]
codex-skill-local init --no-select [project_dir]
```

交互式选择 skills：

```bash
codex-skill-local select [project_dir]
```

非交互式选择 skills：

```bash
codex-skill-local select --skills taste-skill,redesign-skill --sync [project_dir]
```

添加或移除单个 skill：

```bash
codex-skill-local add frontend-design/taste-skill [project_dir]
codex-skill-local add /absolute/path/to/skill [project_dir]
codex-skill-local remove taste-skill [project_dir]
```

查看项目或 library 状态：

```bash
codex-skill-local status [project_dir]
codex-skill-local library tree
```

覆盖默认 library 路径：

```bash
CODEX_SKILL_LIBRARY=/path/to/skill-library codex-skill-local library tree
codex-skill-local --library /path/to/skill-library select
```

## 项目元数据

每次应用选择后，工具会写入：

```text
<project>/.codex/project-skills.toml
```

示例：

```toml
[selection]
source_library = "/Users/example/skill-library"
last_updated = "2026-06-25T11:30:30+00:00"
selected = [
  "drawio-skill",
  "taste-skill",
]
```

## 开发

运行测试：

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

不安装，直接从源码运行：

```bash
PYTHONPATH=src python3 -m codex_skill_local.cli library tree
```

## 设计说明

项目默认使用软链接，而不是复制 skill 文件夹。这样 skill 的真实内容可以集中维护，
每个项目只控制哪些 skills 对 Codex 可见。

交互模式采用同步语义：勾选状态就是项目中 library-managed skills 的目标状态。
非交互模式只有在传入 `--sync` 时，才会移除未列出的 library skills。

## 许可证

MIT
