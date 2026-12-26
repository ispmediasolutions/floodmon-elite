#!/usr/bin/env bash
set -Eeuo pipefail

REPO_URL="https://github.com/ispmediasolutions/floodmon-elite.git"
INSTALL_DIR="/opt/floodmon-elite"
CONFIG_DIR="/etc/floodmon"
STATE_DIR="/var/lib/floodmon"
LOG_DIR="/var/log/floodmon"
SERVICE_FILE="/etc/systemd/system/floodmon.service"
SERVICE_USER="root"

if [[ "${EUID}" -ne 0 ]]; then
  echo "ERROR: ejecuta este instalador como root: sudo bash install.sh"
  exit 1
fi

if [[ ! -r /etc/os-release ]]; then
  echo "ERROR: no se puede identificar la distribución."
  exit 1
fi
. /etc/os-release
if [[ "${ID:-}" != "ubuntu" ]]; then
  echo "ERROR: este instalador está preparado para Ubuntu 22.04/24.04/26.04."
  exit 1
fi
case "${VERSION_ID:-}" in
  22.04|24.04|26.04) ;;
  *) echo "ERROR: versión no validada: ${VERSION_ID:-desconocida}"; exit 1 ;;
esac

echo "== FLOODMON ELITE | instalación segura =="
echo "Modo inicial: OBSERVE. No se instalarán reglas de firewall ni bloqueos."
read -r -p "Ruta del log a observar [/var/log/nginx/error.log]: " LOG_PATH
LOG_PATH="${LOG_PATH:-/var/log/nginx/error.log}"

if [[ ! -f "$LOG_PATH" ]]; then
  echo "ERROR: el archivo no existe: $LOG_PATH"
  echo "Identifica primero el log real de Nginx/Xtream y vuelve a ejecutar."
  exit 1
fi
if [[ ! -r "$LOG_PATH" ]]; then
  echo "ERROR: el log no es legible por root: $LOG_PATH"
  exit 1
fi

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y git python3 python3-venv ca-certificates

if [[ -d "$INSTALL_DIR/.git" ]]; then
  git -C "$INSTALL_DIR" fetch --depth=1 origin main
  git -C "$INSTALL_DIR" reset --hard origin/main
elif [[ -e "$INSTALL_DIR" ]]; then
  echo "ERROR: $INSTALL_DIR existe y no es un repositorio Git. No se sobrescribirá."
  exit 1
else
  git clone --depth=1 --branch main "$REPO_URL" "$INSTALL_DIR"
fi

if [[ ! -f "$INSTALL_DIR/core/floodmon.py" ]]; then
  echo "ERROR: no se encontró core/floodmon.py en el repositorio."
  exit 1
fi

install -d -m 0750 "$CONFIG_DIR" "$STATE_DIR" "$LOG_DIR"
if [[ ! -f "$CONFIG_DIR/whitelist.txt" ]]; then
  install -m 0640 /dev/null "$CONFIG_DIR/whitelist.txt"
fi

VENV="$INSTALL_DIR/.venv"
python3 -m venv "$VENV"
"$VENV/bin/pip" install --upgrade pip
# El motor de observación usa solo la biblioteca estándar de Python.
# No se instala ni se habilita el dashboard en este instalador inicial.

ENV_FILE="$CONFIG_DIR/floodmon.env"
if [[ -f "$ENV_FILE" ]]; then
  cp -a "$ENV_FILE" "$ENV_FILE.backup.$(date +%Y%m%d%H%M%S)"
fi
cat > "$ENV_FILE" <<EOF
FLOODMON_LOG=$LOG_PATH
FLOODMON_WHITELIST_FILE=$CONFIG_DIR/whitelist.txt
FLOODMON_DETECTED_LOG=$LOG_DIR/events.jsonl
FLOODMON_IPSET=floodset4
FLOODMON_THRESHOLD=15
FLOODMON_WINDOW_SECONDS=30
FLOODMON_ENFORCE_BLOCKS=false
FLOODMON_POLL_SECONDS=0.25
EOF
chmod 0640 "$ENV_FILE"

cat > "$SERVICE_FILE" <<EOF
[Unit]
Description=FLOODMON ELITE - log monitor (observe-only)
After=network.target
Wants=network.target

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_USER
EnvironmentFile=$ENV_FILE
ExecStart=$VENV/bin/python $INSTALL_DIR/core/floodmon.py
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true
ProtectHome=read-only
ProtectSystem=full
ReadWritePaths=$LOG_DIR
ReadOnlyPaths=$LOG_PATH $CONFIG_DIR/whitelist.txt
UMask=0027

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now floodmon.service

echo
echo "Instalación completada."
echo "Servicio: systemctl status floodmon --no-pager"
echo "Eventos:  tail -f $LOG_DIR/events.jsonl"
echo "Logs:     journalctl -u floodmon -f"
echo "Config:   $ENV_FILE"
echo
echo "IMPORTANTE: el parser actual extrae cualquier IPv4 de cada línea."
echo "Mantén FLOODMON_ENFORCE_BLOCKS=false hasta validar el formato del log."
