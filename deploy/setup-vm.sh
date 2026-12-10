#!/bin/bash
set -euo pipefail

sudo apt-get update
sudo apt-get install -y docker.io docker-compose-plugin
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"

sudo iptables -I INPUT -p tcp --dport 80 -j ACCEPT
echo iptables-persistent iptables-persistent/autosave_v4 boolean true | sudo debconf-set-selections
echo iptables-persistent iptables-persistent/autosave_v6 boolean true | sudo debconf-set-selections
sudo apt-get install -y iptables-persistent

git clone https://github.com/szymonkluba/secret-santa.git ~/secret-santa
cd ~/secret-santa

cat > .env << 'ENVEOF'
ADMIN_PASSWORD=<set-your-password>
SECRET_KEY=<set-a-random-string>
ENVEOF

echo "Setup complete. Edit ~/secret-santa/.env, then run: docker compose up -d --build"
