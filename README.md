# gh-skill-setup

一条命令，自动完成 GitHub 项目初始化全流程：建仓库 → 推骨架代码 → 创建 Issues roadmap。

## 快速开始

```bash
pip install -r requirements.txt
cp .env.example .env   # 填入 GITHUB_TOKEN 和 GITHUB_USERNAME
```

## 用法

```bash
# 描述你的项目，其余全自动
python setup.py "AI 新闻聚合机器人，每天发送飞书消息"

# 指定仓库名
python setup.py "飞书 Webhook 通知服务" --name feishu-notifier

# 创建私有仓库
python setup.py "内部数据抓取工具" --private
```

## 自动检测项目类型

| 类型 | 触发关键词 | 生成文件 |
|------|-----------|---------|
| `python-bot` | bot、机器人、自动化、cron | `src/main.py` `src/core.py` `config.py` |
| `web-scraper` | 爬虫、抓取、scraper、crawl | `src/scraper.py` `src/parser.py` `src/storage.py` |
| `api-service` | api、接口、后端、fastapi | `app/main.py` `app/routes/` `app/models.py` |
| `general` | 其他 | `src/main.py` `config.py` |

## 自动创建的 Issues

每个项目自动生成 4 个带标签的 Issue：

1. `[setup]` 环境配置与依赖安装
2. `[implementation]` 核心功能实现
3. `[integration]` 外部服务对接
4. `[deployment]` 部署与定时任务

## 环境变量

| 变量 | 必填 | 说明 |
|------|------|------|
| `GITHUB_TOKEN` | ✅ | Personal Access Token（需要 `repo` 权限） |
| `GITHUB_USERNAME` | ✅ | GitHub 用户名 |
| `ANTHROPIC_API_KEY` | 可选 | 有则用 Claude 生成仓库名，否则用规则生成 |
