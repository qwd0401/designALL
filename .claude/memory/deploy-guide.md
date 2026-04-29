---
name: "部署配置说明"
description: "项目部署方式、常用命令和故障排查"
type: reference
---

## 快速部署命令

### Docker Compose（生产环境）
```bash
docker-compose up -d
docker-compose logs -f
docker-compose down
```

### 本地开发
```bash
./start-local.sh
```

### 单容器（快速演示）
```bash
docker-compose --profile single up -d
```

## 访问地址
- 前端: http://localhost (或 :5173 开发模式)
- API: http://localhost:8001
- 文档: http://localhost:8001/docs

## 故障排查
- 查看日志: `docker-compose logs -f`
- 端口冲突: 检查 80/8001/5173 端口
- 重建镜像: `docker-compose build --no-cache`
