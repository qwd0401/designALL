#!/bin/bash

# 部署脚本 - 构建并准备部署文件

set -e

echo "🚀 开始构建和部署准备..."

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. 构建前端
echo -e "${YELLOW}📦 步骤 1/3: 构建前端...${NC}"
cd frontend

# 检查 node_modules
if [ ! -d "node_modules" ]; then
    echo "安装 npm 依赖..."
    npm install
fi

# 构建
npm run build
echo -e "${GREEN}✓ 前端构建完成${NC}"

# 2. 准备部署目录
cd ..
echo -e "${YELLOW}📁 步骤 2/3: 准备部署文件...${NC}"

# 创建部署目录
DEPLOY_DIR="deploy-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$DEPLOY_DIR"

# 复制必要文件
cp -r backend "$DEPLOY_DIR/"
cp -r image_gen_agent "$DEPLOY_DIR/"
cp -r frontend/dist "$DEPLOY_DIR/frontend/"
cp requirements.txt "$DEPLOY_DIR/" 2>/dev/null || true
cp README.md "$DEPLOY_DIR/" 2>/dev/null || true

# 创建启动脚本
cat > "$DEPLOY_DIR/start.sh" << 'EOF'
#!/bin/bash

# 启动脚本
echo "🚀 启动应用..."

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 未安装"
    exit 1
fi

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "📦 安装依赖..."
pip install -q -r backend/requirements.txt

# 启动后端
echo "🌐 启动后端服务 (http://localhost:8001)..."
PYTHONPATH=. python3 -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload &
BACKEND_PID=$!

# 启动前端（使用 Python 简单 HTTP 服务器）
echo "🎨 启动前端服务 (http://localhost:8080)..."
cd frontend/dist
python3 -m http.server 8080 &
FRONTEND_PID=$!

cd ../..

echo ""
echo "✅ 应用已启动!"
echo "   前端: http://localhost:8080"
echo "   后端: http://localhost:8001"
echo "   API 文档: http://localhost:8001/docs"
echo ""
echo "按 Ctrl+C 停止服务"

# 等待中断
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT
wait
EOF

chmod +x "$DEPLOY_DIR/start.sh"

# 创建 requirements.txt（如果不存在）
if [ ! -f "$DEPLOY_DIR/backend/requirements.txt" ]; then
    cat > "$DEPLOY_DIR/backend/requirements.txt" << 'EOF'
fastapi>=0.109.0
uvicorn[standard]>=0.27.0
pydantic>=2.5.0
websockets>=12.0
EOF
fi

echo -e "${GREEN}✓ 部署文件准备完成: $DEPLOY_DIR/${NC}"

# 3. 完成
echo ""
echo -e "${GREEN}🎉 构建和部署准备完成!${NC}"
echo ""
echo "部署目录: $DEPLOY_DIR/"
echo ""
echo "部署方式:"
echo "  1. 本地运行: cd $DEPLOY_DIR && ./start.sh"
echo "  2. 上传服务器: scp -r $DEPLOY_DIR user@server:/path/"
echo "  3. Docker 部署: docker-compose up -d"
echo ""
echo "访问地址:"
echo "  - 前端: http://localhost (或服务器 IP)"
echo "  - 后端: http://localhost:8001"
echo "  - API 文档: http://localhost:8001/docs"
echo ""
