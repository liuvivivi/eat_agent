#!/usr/bin/env bash
# Eat Agent 一键部署脚本（Ubuntu/Debian，2核2G 足够）
#
# 用法：
#   1) 先把整个项目放到服务器上（git clone 或 scp/rsync 到任意目录）
#   2) 以普通用户（有 sudo 权限）在项目根目录执行：
#        ./deploy/deploy.sh
#   ⚠️ 不要用 `sudo ./deploy/deploy.sh`，脚本内部会在需要时自行调用 sudo
set -euo pipefail

# ===== 配置区（按需修改）=====
DOMAIN="your-domain.com"          # 域名；没有域名可暂时填服务器公网 IP
# ============================

CODE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BACKEND_DIR="${CODE_DIR}/backend"
WEB_ROOT="/var/www/eat_agent"
SERVICE_USER="${USER}"

echo "代码目录: ${CODE_DIR}"
echo "运行用户: ${SERVICE_USER}"
echo "访问域名: ${DOMAIN}"
echo ""

echo "==> [1/7] 安装系统依赖（nginx / python3 / certbot / nodejs）..."
sudo apt-get update
sudo apt-get install -y nginx python3 python3-venv python3-pip certbot python3-certbot-nginx curl

if ! command -v node >/dev/null 2>&1; then
  echo "    -> 安装 Node.js 20 ..."
  curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
  sudo apt-get install -y nodejs
fi

echo "==> [2/7] 配置后端 Python 虚拟环境 ..."
cd "${BACKEND_DIR}"
python3 -m venv .venv
./.venv/bin/pip install --upgrade pip
./.venv/bin/pip install -r requirements.txt
if [ ! -f .env ]; then cp .env.example .env; fi

echo "==> [3/7] 构建前端 ..."
cd "${CODE_DIR}/frontend"
npm install
npm run build

echo "==> [4/7] 部署前端静态文件到 ${WEB_ROOT} ..."
sudo mkdir -p "${WEB_ROOT}"
sudo rm -rf "${WEB_ROOT:?}"/*
sudo cp -r dist/* "${WEB_ROOT}/"
sudo chmod -R a+rX "${WEB_ROOT}"

echo "==> [5/7] 配置 nginx ..."
sudo sed "s/your-domain.com/${DOMAIN}/g" "${CODE_DIR}/deploy/nginx.conf" \
  | sudo tee /etc/nginx/sites-available/eat-agent >/dev/null
sudo ln -sf /etc/nginx/sites-available/eat-agent /etc/nginx/sites-enabled/eat-agent
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx

echo "==> [6/7] 配置并启动后端 systemd 服务 ..."
sudo sed -e "s|__APP_DIR__|${CODE_DIR}|g" -e "s/__USER__/${SERVICE_USER}/g" \
  "${CODE_DIR}/deploy/eat-agent.service" \
  | sudo tee /etc/systemd/system/eat-agent.service >/dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now eat-agent

echo "==> [7/7] 验证 ..."
sleep 2
curl -sf http://127.0.0.1:8000/api/health && echo "" || echo "⚠️ 后端未就绪，请检查: sudo journalctl -u eat-agent -f"

echo ""
echo "======================================================"
echo " ✅ 部署完成！"
echo "    前端访问:   http://${DOMAIN}"
echo "    后端健康检查: curl http://127.0.0.1:8000/api/health"
echo ""
echo " ⚠️  务必编辑 ${BACKEND_DIR}/.env 填入 DEEPSEEK_API_KEY，然后："
echo "      sudo systemctl restart eat-agent"
echo ""
echo " 🔒 申请 HTTPS（PWA 的 Service Worker 强制要求 HTTPS）："
echo "      sudo certbot --nginx -d ${DOMAIN}"
echo "======================================================"
